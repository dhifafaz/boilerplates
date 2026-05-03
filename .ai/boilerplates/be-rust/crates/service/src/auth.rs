use std::time::{SystemTime, UNIX_EPOCH};

use chrono::Utc;
use be_auth::{
    jwt::{decode_jwt, sign_jwt, TokenResponse},
    password::verify_password,
};
use be_config::AppConfig;
use be_core::{BeError, BeResult};
use be_db::collection;
use be_dto::auth::AuthDto;
use mongodb::bson::{doc, Document};
use serde_json::{json, Value};
use tracing::{info, warn};

use crate::user::sanitize_user;

const LOGIN_FAIL_LIMIT: i64 = 5;
const LOGIN_FAIL_WINDOW_SECS: usize = 900;
const SESSION_TTL_SECS: usize = 86_400;

/// Authentication service.
///
/// Phase 1 implements the core login/logout/refresh/validate flow against
/// MongoDB (`users` collection) + Redis (session + rate-limit keys).
/// Complex integrations (Keycloak, Google SSO, 2FA, email OTP) are stubbed
/// and will be filled in Phase 4.
pub struct AuthService {
    db_name: String,
    col_name: String,
    jwt_config: be_config::JwtConfig,
}

impl AuthService {
    pub fn new(config: &AppConfig) -> Self {
        Self {
            db_name: config.mongo_db.clone(),
            col_name: config.collections.user.clone(),
            jwt_config: config.jwt.clone(),
        }
    }

    fn users(&self) -> mongodb::Collection<Document> {
        collection(&self.db_name, &self.col_name)
    }
}

// ---------------------------------------------------------------------------
// Login
// ---------------------------------------------------------------------------

impl AuthService {
    /// Authenticate by email/username/phone + password.
    ///
    /// Returns an envelope matching Python's `Auth.login()`:
    /// `{ "auth": { token, refreshToken, expire }, "user": { ... } }`
    pub async fn login(&self, dto: AuthDto) -> BeResult<Value> {
        let identifier = dto
            .email
            .as_deref()
            .ok_or_else(|| BeError::validation("email is required"))?;
        let password = dto
            .password
            .as_deref()
            .ok_or_else(|| BeError::validation("password is required"))?;

        // Rate-limit check
        self.check_login_lock(identifier).await?;

        let user_doc = self.find_user_by_identifier(identifier).await?;
        let user_id = user_doc
            .get_str("_id")
            .map_err(|_| BeError::internal_msg("User missing _id"))?
            .to_string();

        // Account state validations (mirrors Python `_process_login_method`)
        validate_account_state(&user_doc)?;

        let stored_hash = user_doc
            .get_str("password")
            .map_err(|_| BeError::authentication("Account has no password set"))?;

        if !verify_password(password, stored_hash)? {
            self.increment_login_fail(identifier).await;
            return Err(BeError::authentication("Invalid credentials"));
        }

        self.reset_login_fail(identifier).await;

        let organization_id = user_doc.get_str("organizationId").ok().map(str::to_string);
        let permission_id = user_doc.get_str("permissionId").ok().map(str::to_string);
        let multi_login = user_doc.get_bool("multiLogin").ok();

        let token = sign_jwt(
            &self.jwt_config,
            &user_id,
            organization_id.as_deref(),
            permission_id.as_deref(),
            multi_login,
        )?;

        // Single-login session enforcement
        if multi_login == Some(false) {
            if let Err(e) = write_session(&user_id, &token.token).await {
                warn!("Failed to write session for user {}: {}", user_id, e);
            }
        }

        // Update lastLogin
        let _ = self
            .users()
            .update_one(
                doc! { "_id": &user_id },
                doc! { "$set": {
                    "lastLogin": mongodb::bson::DateTime::now(),
                    "login": true,
                    "updatedAt": mongodb::bson::DateTime::now(),
                }},
            )
            .await;

        info!("User logged in: {user_id}");

        Ok(build_login_response(user_doc, &token))
    }

    /// Logout: clear session in Redis.
    pub async fn logout(&self, token: Option<&str>) -> BeResult<Value> {
        if !self.jwt_config.active {
            return Ok(json!({ "message": "Logged out" }));
        }

        let Some(token) = token else {
            return Ok(json!({ "message": "Logged out" }));
        };

        // Strip "Bearer " prefix if present
        let token = token.strip_prefix("Bearer ").unwrap_or(token);

        if let Ok(claims) = decode_jwt(&self.jwt_config, token, true) {
            let _ = delete_session(&claims.user_id).await;
            info!("User logged out: {}", claims.user_id);
        }

        Ok(json!({ "message": "Logged out" }))
    }

    /// Validate a token — return `{"status": "active"}` or full user if requested.
    pub async fn validate(&self, token: &str, full_response: bool) -> BeResult<Value> {
        let token = token.strip_prefix("Bearer ").unwrap_or(token);
        let claims = decode_jwt(&self.jwt_config, token, true)?;

        if !full_response {
            return Ok(json!({ "status": "active" }));
        }

        let user_doc = self
            .users()
            .find_one(doc! { "_id": &claims.user_id })
            .await
            .map_err(|e| BeError::internal_msg(format!("MongoDB: {e}")))?
            .ok_or_else(|| BeError::resource_not_found("User", &claims.user_id))?;

        let new_token = sign_jwt(
            &self.jwt_config,
            &claims.user_id,
            claims.organization_id.as_deref(),
            claims.permission_id.as_deref(),
            claims.multi_login,
        )?;

        Ok(build_login_response(user_doc, &new_token))
    }

    /// Refresh access + refresh tokens.
    pub async fn refresh(
        &self,
        refresh_token: &str,
        user_id_override: Option<&str>,
        organization_id_override: Option<&str>,
        permission_id_override: Option<&str>,
    ) -> BeResult<TokenResponse> {
        let token = refresh_token.strip_prefix("Bearer ").unwrap_or(refresh_token);
        let claims = decode_jwt(&self.jwt_config, token, true)?;

        // 30-day refresh window
        let now = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .expect("time went backwards")
            .as_secs_f64();
        let thirty_days = 30.0 * 86_400.0;
        if claims.expire + thirty_days < now {
            return Err(BeError::authentication(
                "Token expired more than 30 days ago",
            ));
        }

        let user_id = user_id_override.unwrap_or(&claims.user_id);
        let organization_id = organization_id_override
            .or(claims.organization_id.as_deref());
        let permission_id = permission_id_override
            .or(claims.permission_id.as_deref());

        // Single-login enforcement
        if claims.multi_login == Some(false) {
            match read_session(user_id).await {
                Ok(Some(stored)) if stored == token => {
                    let _ = delete_session(user_id).await;
                }
                _ => {
                    return Err(BeError::authentication(
                        "No active session found for user",
                    ))
                }
            }
        }

        let new_token = sign_jwt(
            &self.jwt_config,
            user_id,
            organization_id,
            permission_id,
            claims.multi_login,
        )?;

        if claims.multi_login == Some(false) {
            let _ = write_session(user_id, &new_token.token).await;
        }

        let _ = self
            .users()
            .update_one(
                doc! { "_id": user_id },
                doc! { "$set": { "lastLogin": mongodb::bson::DateTime::now() }},
            )
            .await;

        info!("Token refreshed for user: {user_id}");
        Ok(new_token)
    }
}

// ---------------------------------------------------------------------------
// Stubbed flows (Phase 4)
// ---------------------------------------------------------------------------

impl AuthService {
    pub async fn login_by_google(&self, _dto: Value) -> BeResult<Value> {
        Err(not_implemented("login_by_google"))
    }

    pub async fn google_exchange_and_get_token(&self, _token: &str) -> BeResult<Value> {
        Err(not_implemented("google_exchange"))
    }

    pub async fn register_google(&self, _dto: Value) -> BeResult<Value> {
        Err(not_implemented("register_google"))
    }

    pub async fn register(&self, _setting_id: Option<&str>, _dto: Value) -> BeResult<Value> {
        Err(not_implemented("register"))
    }

    pub async fn verify_register_otp(&self, _otp: &str) -> BeResult<Value> {
        Err(not_implemented("verify_register_otp"))
    }

    pub async fn request_change(
        &self,
        _setting_id: Option<&str>,
        _dto: Value,
    ) -> BeResult<Value> {
        Err(not_implemented("request_change_password"))
    }

    pub async fn verify_otp(&self, _otp: &str) -> BeResult<Value> {
        Err(not_implemented("verify_password_otp"))
    }

    pub async fn change_password_by_otp(&self, _dto: Value) -> BeResult<Value> {
        Err(not_implemented("change_password_by_otp"))
    }

    pub async fn request_verify_email(
        &self,
        _setting_id: Option<&str>,
        _dto: Value,
    ) -> BeResult<Value> {
        Err(not_implemented("request_verify_email"))
    }

    pub async fn verify_email(&self, _token: &str) -> BeResult<Value> {
        Err(not_implemented("verify_email"))
    }
}

/// Two-factor service — Phase 4 stub.
pub struct TwoFactorService;

impl Default for TwoFactorService {
    fn default() -> Self {
        Self::new()
    }
}

impl TwoFactorService {
    pub fn new() -> Self {
        Self
    }

    pub async fn generate_2fa(&self, _dto: Value) -> BeResult<Value> {
        Err(not_implemented("generate_2fa"))
    }

    pub async fn verify_two_factor(&self, _dto: Value) -> BeResult<Value> {
        Err(not_implemented("verify_2fa"))
    }

    pub async fn resend_2fa(&self, _dto: Value) -> BeResult<Value> {
        Err(not_implemented("resend_2fa"))
    }
}

fn not_implemented(op: &str) -> BeError {
    BeError::validation(format!(
        "'{op}' is not yet migrated — Phase 4 feature"
    ))
}

// ---------------------------------------------------------------------------
// User lookup helpers
// ---------------------------------------------------------------------------

impl AuthService {
    /// Find a user by email OR username OR phone (matches Python behavior).
    async fn find_user_by_identifier(&self, identifier: &str) -> BeResult<Document> {
        let query = doc! {
            "$or": [
                { "email": identifier },
                { "username": identifier },
                { "phone": identifier },
            ]
        };

        self.users()
            .find_one(query)
            .await
            .map_err(|e| BeError::internal_msg(format!("MongoDB: {e}")))?
            .ok_or_else(|| BeError::authentication("User not found"))
    }
}

// ---------------------------------------------------------------------------
// Rate-limit helpers (Redis)
// ---------------------------------------------------------------------------

impl AuthService {
    async fn check_login_lock(&self, identifier: &str) -> BeResult<()> {
        use redis::AsyncCommands;
        let mut conn = be_db::redis_conn();
        let locked: Option<String> = conn
            .get(format!("login_lock:{identifier}"))
            .await
            .unwrap_or(None);
        if locked.is_some() {
            return Err(BeError::permission(
                "Account is temporarily locked due to too many failed login attempts",
            ));
        }
        Ok(())
    }

    async fn increment_login_fail(&self, identifier: &str) {
        use redis::AsyncCommands;
        let mut conn = be_db::redis_conn();
        let key = format!("login_fail:{identifier}");
        let count: i64 = conn.incr(&key, 1).await.unwrap_or(0);
        let _: Result<(), _> = conn.expire(&key, LOGIN_FAIL_WINDOW_SECS as i64).await;
        if count >= LOGIN_FAIL_LIMIT {
            let _: Result<(), _> = conn
                .set_ex(
                    format!("login_lock:{identifier}"),
                    "1",
                    LOGIN_FAIL_WINDOW_SECS as u64,
                )
                .await;
        }
    }

    async fn reset_login_fail(&self, identifier: &str) {
        use redis::AsyncCommands;
        let mut conn = be_db::redis_conn();
        let _: Result<(), _> = conn.del(format!("login_fail:{identifier}")).await;
        let _: Result<(), _> = conn.del(format!("login_lock:{identifier}")).await;
    }
}

// ---------------------------------------------------------------------------
// Session helpers (Redis)
// ---------------------------------------------------------------------------

async fn write_session(user_id: &str, token: &str) -> BeResult<()> {
    use redis::AsyncCommands;
    let mut conn = be_db::redis_conn();
    conn.set_ex::<_, _, ()>(format!("session:{user_id}"), token, SESSION_TTL_SECS as u64)
        .await
        .map_err(|e| BeError::internal_msg(format!("Redis set_ex: {e}")))
}

async fn read_session(user_id: &str) -> BeResult<Option<String>> {
    use redis::AsyncCommands;
    let mut conn = be_db::redis_conn();
    conn.get::<_, Option<String>>(format!("session:{user_id}"))
        .await
        .map_err(|e| BeError::internal_msg(format!("Redis get: {e}")))
}

async fn delete_session(user_id: &str) -> BeResult<()> {
    use redis::AsyncCommands;
    let mut conn = be_db::redis_conn();
    conn.del::<_, ()>(format!("session:{user_id}"))
        .await
        .map_err(|e| BeError::internal_msg(format!("Redis del: {e}")))
}

// ---------------------------------------------------------------------------
// Validation & response builders
// ---------------------------------------------------------------------------

fn validate_account_state(user_doc: &Document) -> BeResult<()> {
    if let Ok(status) = user_doc.get_str("status") {
        match status {
            "deleted" => return Err(BeError::permission("Account has been deleted")),
            "blocked" => return Err(BeError::permission("Account has been blocked")),
            _ => {}
        }
    }

    if user_doc
        .get_bool("login")
        .ok()
        .map(|v| !v)
        .unwrap_or(false)
    {
        return Err(BeError::permission("User doesn't have login access"));
    }

    // Check expiredDate
    if let Ok(expired) = user_doc.get_i64("expiredDate") {
        let now = Utc::now().timestamp_millis();
        if expired > 0 && expired < now {
            return Err(BeError::permission("Account has been expired"));
        }
    }

    Ok(())
}

fn build_login_response(user_doc: Document, token: &TokenResponse) -> Value {
    let user = sanitize_user(user_doc);
    json!({
        "auth": {
            "token": token.token,
            "refreshToken": token.refresh_token,
            "expire": token.expire,
        },
        "user": user,
    })
}
