use std::time::Instant;

use axum::{
    extract::{Query, State},
    http::{header::SET_COOKIE, HeaderMap, HeaderValue},
    response::IntoResponse,
    routing::{delete, get, post},
    Json, Router,
};
use serde::Deserialize;
use serde_json::Value;

use be_auth::bearer::JwtRefresh;
use be_core::{BaseResponse, BeError, BeResult};
use be_dto::auth::{
    AuthDto, ChangePasswordOtpDto, GenerateTwoFactorDto, GoogleSsoRequest, RegisterDto,
    RequestChangeDto, TwoFactorResendDto, TwoFactorVerifyDto,
};
use be_dto::user::CreateUserDto;
use be_service::{AuthService, TwoFactorService};

use crate::state::AppState;

// ---------------------------------------------------------------------------
// Router
// ---------------------------------------------------------------------------

pub fn router() -> Router<AppState> {
    Router::new()
        // Core authentication flow
        .route("/auth/login", post(login))
        .route("/auth/logout", delete(logout))
        .route("/auth/validate", get(validate))
        .route("/auth/refresh", get(refresh))
        // Google SSO (Phase 4 stub)
        .route("/auth/google", get(google_authorize))
        .route("/auth/google/callback", post(google_callback))
        .route("/auth/google/token_exchange", post(google_token_exchange))
        .route("/auth/google/register", post(google_register))
        // Register / email verification (Phase 4 stub)
        .route("/auth/register", post(register))
        .route("/auth/verification", post(verification))
        .route("/auth/verify-email/request", post(request_verify_email))
        .route("/auth/verify-email", get(verify_email))
        // Forgot password (Phase 4 stub)
        .route("/auth/forgot-password/change", post(change_password))
        .route("/auth/forgot-password/request", post(request_change_password))
        .route("/auth/forgot-password/verify", post(change_password_verify))
        // 2FA (Phase 4 stub)
        .route("/auth/2fa/generate", post(generate_2fa))
        .route("/auth/2fa/verify", post(verify_2fa))
        .route("/auth/2fa/resend", post(resend_2fa))
}

fn svc(state: &AppState) -> AuthService {
    AuthService::new(state.as_ref())
}

// ---------------------------------------------------------------------------
// Core auth handlers
// ---------------------------------------------------------------------------

#[utoipa::path(
    post,
    path = "/auth/login",
    tag = "auth",
    request_body = AuthDto,
    responses(
        (status = 200, description = "Login successful"),
        (status = 400, description = "Invalid credentials"),
        (status = 403, description = "Account blocked / expired")
    )
)]
pub async fn login(
    State(state): State<AppState>,
    Json(dto): Json<AuthDto>,
) -> BeResult<impl IntoResponse> {
    let t = Instant::now();
    let cfg = state.as_ref();

    let mut data = svc(&state).login(dto).await?;

    // Extract token info for cookies, then strip it from the body
    let (token, refresh_token, expired_secs, refresh_secs) = {
        let auth = data
            .get_mut("auth")
            .and_then(|v| v.as_object())
            .cloned()
            .unwrap_or_default();
        let token = auth
            .get("token")
            .and_then(|v| v.as_str())
            .unwrap_or("")
            .to_string();
        let refresh_token = auth
            .get("refreshToken")
            .and_then(|v| v.as_str())
            .unwrap_or("")
            .to_string();
        (
            token,
            refresh_token,
            cfg.jwt.expired_seconds,
            cfg.jwt.refresh_seconds,
        )
    };
    if let Some(obj) = data.as_object_mut() {
        obj.remove("auth");
    }

    let mut headers = HeaderMap::new();
    set_cookie(&mut headers, "token", &token, expired_secs);
    set_cookie(&mut headers, "refresh_token", &refresh_token, refresh_secs);

    Ok((headers, Json(BaseResponse::new(data, t.elapsed()))))
}

#[utoipa::path(
    delete,
    path = "/auth/logout",
    tag = "auth",
    security(("bearer_auth" = [])),
    responses((status = 200, description = "Logout successful"))
)]
pub async fn logout(
    State(state): State<AppState>,
    _refresh: JwtRefresh,
    headers: HeaderMap,
) -> BeResult<impl IntoResponse> {
    let t = Instant::now();
    let token = headers
        .get(axum::http::header::AUTHORIZATION)
        .and_then(|v| v.to_str().ok())
        .or_else(|| cookie_value(&headers, "token"))
        .map(str::to_string);

    let data = svc(&state).logout(token.as_deref()).await?;

    let mut resp_headers = HeaderMap::new();
    clear_cookie(&mut resp_headers, "token");
    clear_cookie(&mut resp_headers, "refresh_token");

    Ok((resp_headers, Json(BaseResponse::new(data, t.elapsed()))))
}

#[utoipa::path(
    get,
    path = "/auth/validate",
    tag = "auth",
    security(("bearer_auth" = [])),
    params(("full_response" = Option<bool>, Query, description = "Return full user data")),
    responses((status = 200, description = "Token valid"))
)]
pub async fn validate(
    State(state): State<AppState>,
    _refresh: JwtRefresh,
    Query(params): Query<FullResponseQuery>,
    headers: HeaderMap,
) -> BeResult<BaseResponse<Value>> {
    let t = Instant::now();
    let token = headers
        .get(axum::http::header::AUTHORIZATION)
        .and_then(|v| v.to_str().ok())
        .or_else(|| cookie_value(&headers, "refresh_token"))
        .ok_or_else(|| BeError::authentication("Missing token"))?;

    let data = svc(&state)
        .validate(token, params.full_response.unwrap_or(false))
        .await?;
    Ok(BaseResponse::new(data, t.elapsed()))
}

#[utoipa::path(
    get,
    path = "/auth/refresh",
    tag = "auth",
    security(("bearer_auth" = [])),
    responses((status = 200, description = "Token refreshed"))
)]
pub async fn refresh(
    State(state): State<AppState>,
    _refresh: JwtRefresh,
    Query(params): Query<RefreshQuery>,
    headers: HeaderMap,
) -> BeResult<impl IntoResponse> {
    let t = Instant::now();
    let cfg = state.as_ref();
    let token = cookie_value(&headers, "refresh_token")
        .ok_or_else(|| BeError::authentication("Missing refresh_token cookie"))?;

    let new_token = svc(&state)
        .refresh(
            token,
            params.user_id.as_deref(),
            params.organization_id.as_deref(),
            params.permission_id.as_deref(),
        )
        .await?;

    let mut resp_headers = HeaderMap::new();
    set_cookie(
        &mut resp_headers,
        "token",
        &new_token.token,
        cfg.jwt.expired_seconds,
    );
    set_cookie(
        &mut resp_headers,
        "refresh_token",
        &new_token.refresh_token,
        cfg.jwt.refresh_seconds,
    );

    Ok((
        resp_headers,
        Json(BaseResponse::new(
            serde_json::json!("Refresh Success"),
            t.elapsed(),
        )),
    ))
}

// ---------------------------------------------------------------------------
// Stubbed Google SSO handlers (Phase 4)
// ---------------------------------------------------------------------------

#[utoipa::path(get, path = "/auth/google", tag = "auth", responses((status = 501, description = "Not implemented")))]
pub async fn google_authorize() -> BeResult<BaseResponse<Value>> {
    Err(BeError::validation(
        "'google_authorize' is not yet migrated — Phase 4 feature",
    ))
}

#[utoipa::path(post, path = "/auth/google/callback", tag = "auth", request_body = GoogleSsoRequest, responses((status = 501, description = "Not implemented")))]
pub async fn google_callback(
    State(state): State<AppState>,
    Json(dto): Json<GoogleSsoRequest>,
) -> BeResult<BaseResponse<Value>> {
    let t = Instant::now();
    let data = svc(&state)
        .login_by_google(serde_json::to_value(dto).unwrap_or_default())
        .await?;
    Ok(BaseResponse::new(data, t.elapsed()))
}

#[derive(Deserialize)]
pub(crate) struct TokenQuery {
    pub token: String,
}

#[utoipa::path(post, path = "/auth/google/token_exchange", tag = "auth", responses((status = 501, description = "Not implemented")))]
pub async fn google_token_exchange(
    State(state): State<AppState>,
    Query(params): Query<TokenQuery>,
) -> BeResult<BaseResponse<Value>> {
    let t = Instant::now();
    let data = svc(&state)
        .google_exchange_and_get_token(&params.token)
        .await?;
    Ok(BaseResponse::new(data, t.elapsed()))
}

#[utoipa::path(post, path = "/auth/google/register", tag = "auth", request_body = CreateUserDto, responses((status = 501, description = "Not implemented")))]
pub async fn google_register(
    State(state): State<AppState>,
    Json(dto): Json<CreateUserDto>,
) -> BeResult<BaseResponse<Value>> {
    let t = Instant::now();
    let data = svc(&state)
        .register_google(serde_json::to_value(dto).unwrap_or_default())
        .await?;
    Ok(BaseResponse::new(data, t.elapsed()))
}

// ---------------------------------------------------------------------------
// Stubbed register / email verification handlers (Phase 4)
// ---------------------------------------------------------------------------

#[derive(Deserialize)]
pub(crate) struct SettingIdQuery {
    pub setting_id: Option<String>,
}

#[utoipa::path(post, path = "/auth/register", tag = "auth", request_body = RegisterDto, responses((status = 501, description = "Not implemented")))]
pub async fn register(
    State(state): State<AppState>,
    Query(params): Query<SettingIdQuery>,
    Json(dto): Json<RegisterDto>,
) -> BeResult<BaseResponse<Value>> {
    let t = Instant::now();
    let data = svc(&state)
        .register(
            params.setting_id.as_deref(),
            serde_json::to_value(dto).unwrap_or_default(),
        )
        .await?;
    Ok(BaseResponse::new(data, t.elapsed()))
}

#[derive(Deserialize)]
pub(crate) struct OtpQuery {
    pub otp: String,
}

#[utoipa::path(post, path = "/auth/verification", tag = "auth", responses((status = 501, description = "Not implemented")))]
pub async fn verification(
    State(state): State<AppState>,
    Query(params): Query<OtpQuery>,
) -> BeResult<BaseResponse<Value>> {
    let t = Instant::now();
    let data = svc(&state).verify_register_otp(&params.otp).await?;
    Ok(BaseResponse::new(data, t.elapsed()))
}

#[utoipa::path(post, path = "/auth/verify-email/request", tag = "auth", request_body = RequestChangeDto, responses((status = 501, description = "Not implemented")))]
pub async fn request_verify_email(
    State(state): State<AppState>,
    Query(params): Query<SettingIdQuery>,
    Json(dto): Json<RequestChangeDto>,
) -> BeResult<BaseResponse<Value>> {
    let t = Instant::now();
    let data = svc(&state)
        .request_verify_email(
            params.setting_id.as_deref(),
            serde_json::to_value(dto).unwrap_or_default(),
        )
        .await?;
    Ok(BaseResponse::new(data, t.elapsed()))
}

#[utoipa::path(get, path = "/auth/verify-email", tag = "auth", responses((status = 501, description = "Not implemented")))]
pub async fn verify_email(
    State(state): State<AppState>,
    Query(params): Query<TokenQuery>,
) -> BeResult<BaseResponse<Value>> {
    let t = Instant::now();
    let data = svc(&state).verify_email(&params.token).await?;
    Ok(BaseResponse::new(data, t.elapsed()))
}

// ---------------------------------------------------------------------------
// Stubbed forgot-password handlers (Phase 4)
// ---------------------------------------------------------------------------

#[utoipa::path(post, path = "/auth/forgot-password/change", tag = "auth", request_body = ChangePasswordOtpDto, responses((status = 501, description = "Not implemented")))]
pub async fn change_password(
    State(state): State<AppState>,
    Json(dto): Json<ChangePasswordOtpDto>,
) -> BeResult<BaseResponse<Value>> {
    let t = Instant::now();
    let data = svc(&state)
        .change_password_by_otp(serde_json::to_value(dto).unwrap_or_default())
        .await?;
    Ok(BaseResponse::new(data, t.elapsed()))
}

#[utoipa::path(post, path = "/auth/forgot-password/request", tag = "auth", request_body = RequestChangeDto, responses((status = 501, description = "Not implemented")))]
pub async fn request_change_password(
    State(state): State<AppState>,
    Query(params): Query<SettingIdQuery>,
    Json(dto): Json<RequestChangeDto>,
) -> BeResult<BaseResponse<Value>> {
    let t = Instant::now();
    let data = svc(&state)
        .request_change(
            params.setting_id.as_deref(),
            serde_json::to_value(dto).unwrap_or_default(),
        )
        .await?;
    Ok(BaseResponse::new(data, t.elapsed()))
}

#[utoipa::path(post, path = "/auth/forgot-password/verify", tag = "auth", responses((status = 501, description = "Not implemented")))]
pub async fn change_password_verify(
    State(state): State<AppState>,
    Query(params): Query<OtpQuery>,
) -> BeResult<BaseResponse<Value>> {
    let t = Instant::now();
    let data = svc(&state).verify_otp(&params.otp).await?;
    Ok(BaseResponse::new(data, t.elapsed()))
}

// ---------------------------------------------------------------------------
// Stubbed 2FA handlers (Phase 4)
// ---------------------------------------------------------------------------

#[utoipa::path(post, path = "/auth/2fa/generate", tag = "auth", request_body = GenerateTwoFactorDto, responses((status = 501, description = "Not implemented")))]
pub async fn generate_2fa(
    Json(dto): Json<GenerateTwoFactorDto>,
) -> BeResult<BaseResponse<Value>> {
    let t = Instant::now();
    let data = TwoFactorService::new()
        .generate_2fa(serde_json::to_value(dto).unwrap_or_default())
        .await?;
    Ok(BaseResponse::new(data, t.elapsed()))
}

#[utoipa::path(post, path = "/auth/2fa/verify", tag = "auth", request_body = TwoFactorVerifyDto, responses((status = 501, description = "Not implemented")))]
pub async fn verify_2fa(
    Json(dto): Json<TwoFactorVerifyDto>,
) -> BeResult<BaseResponse<Value>> {
    let t = Instant::now();
    let data = TwoFactorService::new()
        .verify_two_factor(serde_json::to_value(dto).unwrap_or_default())
        .await?;
    Ok(BaseResponse::new(data, t.elapsed()))
}

#[utoipa::path(post, path = "/auth/2fa/resend", tag = "auth", request_body = TwoFactorResendDto, responses((status = 501, description = "Not implemented")))]
pub async fn resend_2fa(
    Json(dto): Json<TwoFactorResendDto>,
) -> BeResult<BaseResponse<Value>> {
    let t = Instant::now();
    let data = TwoFactorService::new()
        .resend_2fa(serde_json::to_value(dto).unwrap_or_default())
        .await?;
    Ok(BaseResponse::new(data, t.elapsed()))
}

// ---------------------------------------------------------------------------
// Query params & cookie helpers
// ---------------------------------------------------------------------------

#[derive(Deserialize)]
pub(crate) struct FullResponseQuery {
    pub full_response: Option<bool>,
}

#[derive(Deserialize)]
pub(crate) struct RefreshQuery {
    pub user_id: Option<String>,
    pub organization_id: Option<String>,
    pub permission_id: Option<String>,
}

fn set_cookie(headers: &mut HeaderMap, name: &str, value: &str, max_age: i64) {
    let cookie = format!(
        "{name}={value}; HttpOnly; Secure; SameSite=Lax; Path=/; Max-Age={max_age}"
    );
    if let Ok(val) = HeaderValue::from_str(&cookie) {
        headers.append(SET_COOKIE, val);
    }
}

fn clear_cookie(headers: &mut HeaderMap, name: &str) {
    let cookie = format!("{name}=; HttpOnly; Secure; SameSite=Lax; Path=/; Max-Age=0");
    if let Ok(val) = HeaderValue::from_str(&cookie) {
        headers.append(SET_COOKIE, val);
    }
}

fn cookie_value<'a>(headers: &'a HeaderMap, name: &str) -> Option<&'a str> {
    let cookie_header = headers.get(axum::http::header::COOKIE)?.to_str().ok()?;
    for cookie in cookie_header.split(';') {
        let cookie = cookie.trim();
        if let Some(value) = cookie.strip_prefix(&format!("{name}=")) {
            return Some(value);
        }
    }
    None
}
