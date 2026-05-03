use async_trait::async_trait;
use axum::{
    extract::FromRequestParts,
    http::{header::AUTHORIZATION, request::Parts},
};
use std::sync::Arc;

use be_config::AppConfig;
use be_core::BeError;

use crate::jwt::{decode_jwt, Claims};

/// Axum extractor that validates the JWT Bearer token from request headers or cookies.
///
/// Equivalent to Python's `JWTBearer` dependency.
///
/// Features:
/// - Reads from `Authorization: Bearer <token>` header
/// - Falls back to `Cookie: token=<value>` if header not present
/// - Validates expiry
/// - Checks Redis session if `multiLogin == false`
///
/// Usage in handlers:
/// ```ignore
/// async fn handler(claims: JwtBearer) -> impl IntoResponse { ... }
/// ```
#[derive(Debug, Clone)]
pub struct JwtBearer(pub Claims);

#[async_trait]
impl<S> FromRequestParts<S> for JwtBearer
where
    S: Send + Sync + AsRef<Arc<AppConfig>>,
{
    type Rejection = BeError;

    async fn from_request_parts(parts: &mut Parts, state: &S) -> Result<Self, Self::Rejection> {
        let config: &Arc<AppConfig> = state.as_ref();

        // Skip JWT validation if JWT is disabled
        if !config.jwt.active {
            return Ok(JwtBearer(Claims {
                user_id: String::new(),
                organization_id: None,
                permission_id: None,
                multi_login: None,
                expire: 0.0,
                token_type: None,
            }));
        }

        let token = extract_token(parts)
            .ok_or_else(|| BeError::authentication("Missing Authentication token"))?;

        let claims = decode_jwt(&config.jwt, &token, false)?;

        // Check Redis session if multiLogin is explicitly false
        if let Some(false) = claims.multi_login {
            check_session(&claims.user_id, &token).await?;
        }

        Ok(JwtBearer(claims))
    }
}

/// Axum extractor for refresh token validation.
///
/// Equivalent to Python's `JWTRefresh` dependency. Reads refresh tokens which may be expired
/// and validates they contain required fields.
///
/// Usage in handlers:
/// ```ignore
/// async fn handler(refresh: JwtRefresh) -> impl IntoResponse { ... }
/// ```
#[derive(Debug, Clone)]
pub struct JwtRefresh(pub Claims);

#[async_trait]
impl<S> FromRequestParts<S> for JwtRefresh
where
    S: Send + Sync + AsRef<Arc<AppConfig>>,
{
    type Rejection = BeError;

    async fn from_request_parts(parts: &mut Parts, state: &S) -> Result<Self, Self::Rejection> {
        let config: &Arc<AppConfig> = state.as_ref();

        let token = extract_token(parts)
            .ok_or_else(|| BeError::authentication("Missing refresh token"))?;

        // Decode with ignore_expired=true to allow expired refresh tokens
        let claims = decode_jwt(&config.jwt, &token, true)?;

        // Validate required fields
        if claims.user_id.is_empty() {
            return Err(BeError::authentication("user_id not found in token"));
        }

        if claims.organization_id.is_none() {
            return Err(BeError::authentication(
                "organization_id not found in token",
            ));
        }

        Ok(JwtRefresh(claims))
    }
}

impl JwtBearer {
    pub fn user_id(&self) -> &str {
        &self.0.user_id
    }

    pub fn organization_id(&self) -> Option<&str> {
        self.0.organization_id.as_deref()
    }

    pub fn permission_id(&self) -> Option<&str> {
        self.0.permission_id.as_deref()
    }

    pub fn multi_login(&self) -> Option<bool> {
        self.0.multi_login
    }
}

impl JwtRefresh {
    pub fn user_id(&self) -> &str {
        &self.0.user_id
    }

    pub fn organization_id(&self) -> Option<&str> {
        self.0.organization_id.as_deref()
    }

    pub fn claims(&self) -> &Claims {
        &self.0
    }
}

// Helper: extract token from Authorization header or Cookie
fn extract_token(parts: &Parts) -> Option<String> {
    // Try Authorization header first
    if let Some(auth_header) = parts.headers.get(AUTHORIZATION) {
        if let Ok(auth_str) = auth_header.to_str() {
            if let Some(token) = auth_str.strip_prefix("Bearer ") {
                return Some(token.to_string());
            }
        }
    }

    // Fall back to Cookie
    if let Some(cookie_header) = parts.headers.get("Cookie") {
        if let Ok(cookie_str) = cookie_header.to_str() {
            for cookie in cookie_str.split(';') {
                let cookie = cookie.trim();
                if let Some(token) = cookie.strip_prefix("token=") {
                    return Some(token.to_string());
                }
                if let Some(token) = cookie.strip_prefix("refresh_token=") {
                    return Some(token.to_string());
                }
            }
        }
    }

    None
}

// Helper: check Redis session for multiLogin=false enforcement
async fn check_session(user_id: &str, token: &str) -> Result<(), BeError> {
    use redis::AsyncCommands;

    let redis_key = format!("session:{user_id}");
    let mut conn = be_db::redis_conn();

    match conn.get::<_, String>(&redis_key).await {
        Ok(stored_token) => {
            if stored_token != token {
                return Err(BeError::permission("Invalid session"));
            }
            Ok(())
        }
        Err(_) => {
            Err(BeError::permission("Session not found"))
        }
    }
}
