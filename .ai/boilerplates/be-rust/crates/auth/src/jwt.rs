use chrono::{TimeZone, Utc};
use jsonwebtoken::{decode, encode, Algorithm, DecodingKey, EncodingKey, Header, Validation};
use serde::{Deserialize, Serialize};
use std::time::{SystemTime, UNIX_EPOCH};

use be_config::JwtConfig;
use be_core::BeError;

/// JWT claims payload — matches the Python token structure.
///
/// NOTE: Uses non-standard field names and expiry mechanism to match Python tokens:
/// - Field names are snake_case (e.g., `user_id`, not `userId`)
/// - Expiry is in `expire` (f64 unix timestamp), not standard `exp`
/// - Manual expiry validation is required (not done by jsonwebtoken lib)
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Claims {
    pub user_id: String,
    #[serde(default)]
    pub organization_id: Option<String>,
    #[serde(default)]
    pub permission_id: Option<String>,
    #[serde(rename = "multiLogin", default)]
    pub multi_login: Option<bool>,
    /// Python stores expiry as float unix timestamp (seconds), not standard JWT `exp` claim
    pub expire: f64,
    #[serde(rename = "type", default)]
    pub token_type: Option<String>,
}

/// Token pair returned after successful authentication.
#[derive(Debug, Clone, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct TokenResponse {
    pub token: String,
    pub refresh_token: String,
    pub expire: String,
}

/// Sign a new JWT access + refresh token pair, matching Python's token structure.
pub fn sign_jwt(
    config: &JwtConfig,
    user_id: &str,
    organization_id: Option<&str>,
    permission_id: Option<&str>,
    multi_login: Option<bool>,
) -> Result<TokenResponse, BeError> {
    let now = current_timestamp();
    let access_expire = now + config.expired_seconds as f64;

    let access_claims = Claims {
        user_id: user_id.to_string(),
        organization_id: organization_id.map(String::from),
        permission_id: permission_id.map(String::from),
        multi_login,
        expire: access_expire,
        token_type: Some("access".to_string()),
    };

    let refresh_claims = Claims {
        expire: now + config.refresh_seconds as f64,
        token_type: Some("refresh".to_string()),
        ..access_claims.clone()
    };

    let access_token = encode(
        &Header::new(Algorithm::HS256),
        &access_claims,
        &EncodingKey::from_secret(config.secret.as_bytes()),
    )
    .map_err(|e| BeError::authentication(format!("Failed to sign access token: {e}")))?;

    let refresh_token = encode(
        &Header::new(Algorithm::HS256),
        &refresh_claims,
        &EncodingKey::from_secret(config.secret.as_bytes()),
    )
    .map_err(|e| BeError::authentication(format!("Failed to sign refresh token: {e}")))?;

    Ok(TokenResponse {
        token: access_token,
        refresh_token,
        expire: format_timestamp(access_expire),
    })
}

/// Decode and validate a JWT token, returning the claims.
///
/// # Arguments
/// * `ignore_expired` - if true, skip expiry validation (used for refresh tokens)
pub fn decode_jwt(
    config: &JwtConfig,
    token: &str,
    ignore_expired: bool,
) -> Result<Claims, BeError> {
    let mut validation = Validation::new(Algorithm::HS256);
    validation.required_spec_claims.clear();

    let token_data = decode::<Claims>(
        token,
        &DecodingKey::from_secret(config.secret.as_bytes()),
        &validation,
    )
    .map_err(|e| BeError::authentication(format!("Invalid token: {e}")))?;

    let claims = token_data.claims;

    if !ignore_expired {
        let now = current_timestamp();
        if claims.expire < now {
            return Err(BeError::authentication("Token expired"));
        }
    }

    Ok(claims)
}

/// Create a random URL-safe token for email verification or other purposes.
pub fn create_token() -> String {
    uuid::Uuid::new_v4().to_string()
}

/// Create an email verification link.
pub fn create_email_link_verification(domain: &str, token: &str) -> String {
    format!("https://{domain}/api/v1/apps/auth/verify-email?token={token}")
}

// Helper: get current unix timestamp as f64
fn current_timestamp() -> f64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .expect("time went backwards")
        .as_secs_f64()
}

// Helper: format timestamp as ISO 8601 string
fn format_timestamp(timestamp: f64) -> String {
    Utc.timestamp_opt(timestamp as i64, (timestamp.fract() * 1_000_000_000.0) as u32)
        .single()
        .map(|dt| dt.format("%Y-%m-%dT%H:%M:%S%.fZ").to_string())
        .unwrap_or_else(|| timestamp.to_string())
}

impl Claims {
    pub fn permission_id(&self) -> Option<&str> {
        self.permission_id.as_deref()
    }

    pub fn organization_id(&self) -> Option<&str> {
        self.organization_id.as_deref()
    }

    /// Create a filter item for FindDTO matching the Python `add_user_filter` pattern.
    pub fn user_filter_item(&self) -> serde_json::Value {
        serde_json::json!({
            "field": "userId",
            "operator": "is",
            "value": { "is": &self.user_id }
        })
    }

    /// Create a filter item for FindDTO matching the Python `add_organization_filter` pattern.
    pub fn org_filter_item(&self) -> Option<serde_json::Value> {
        self.organization_id.as_ref().map(|org_id| {
            serde_json::json!({
                "field": "organizationId",
                "operator": "is",
                "value": { "is": org_id }
            })
        })
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_round_trip_token() {
        let config = JwtConfig {
            secret: "test_secret_key_1234567890".to_string(),
            algorithm: "HS256".to_string(),
            expired_seconds: 3600,
            refresh_seconds: 604800,
            active: true,
            api_gateway_active: true,
        };

        let response = sign_jwt(&config, "user123", Some("org456"), Some("perm789"), Some(true))
            .expect("Failed to sign token");

        let claims = decode_jwt(&config, &response.token, false)
            .expect("Failed to decode token");

        assert_eq!(claims.user_id, "user123");
        assert_eq!(claims.organization_id, Some("org456".to_string()));
        assert_eq!(claims.permission_id, Some("perm789".to_string()));
        assert_eq!(claims.multi_login, Some(true));
        assert_eq!(claims.token_type, Some("access".to_string()));
    }

    #[test]
    fn test_expired_token_rejected() {
        let config = JwtConfig {
            secret: "test_secret_key_1234567890".to_string(),
            algorithm: "HS256".to_string(),
            expired_seconds: 3600,
            refresh_seconds: 604800,
            active: true,
            api_gateway_active: true,
        };

        let claims = Claims {
            user_id: "user123".to_string(),
            organization_id: None,
            permission_id: None,
            multi_login: None,
            expire: current_timestamp() - 100.0,
            token_type: Some("access".to_string()),
        };

        let token = encode(
            &Header::new(Algorithm::HS256),
            &claims,
            &EncodingKey::from_secret(config.secret.as_bytes()),
        )
        .expect("Failed to encode token");

        let result = decode_jwt(&config, &token, false);
        assert!(result.is_err(), "Expired token should be rejected");
    }

    #[test]
    fn test_refresh_token_allows_expired() {
        let config = JwtConfig {
            secret: "test_secret_key_1234567890".to_string(),
            algorithm: "HS256".to_string(),
            expired_seconds: 3600,
            refresh_seconds: 604800,
            active: true,
            api_gateway_active: true,
        };

        let claims = Claims {
            user_id: "user123".to_string(),
            organization_id: Some("org456".to_string()),
            permission_id: None,
            multi_login: None,
            expire: current_timestamp() - 100.0,
            token_type: Some("refresh".to_string()),
        };

        let token = encode(
            &Header::new(Algorithm::HS256),
            &claims,
            &EncodingKey::from_secret(config.secret.as_bytes()),
        )
        .expect("Failed to encode token");

        let result = decode_jwt(&config, &token, true);
        assert!(result.is_ok(), "Expired refresh token should be allowed when ignore_expired=true");
    }

    #[test]
    fn test_create_token() {
        let token1 = create_token();
        let token2 = create_token();
        assert!(!token1.is_empty());
        assert!(!token2.is_empty());
        assert_ne!(token1, token2);
    }

    #[test]
    fn test_email_verification_link() {
        let link = create_email_link_verification("example.com", "test_token_123");
        assert_eq!(
            link,
            "https://example.com/api/v1/apps/auth/verify-email?token=test_token_123"
        );
    }
}
