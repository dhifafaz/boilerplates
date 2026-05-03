use serde::Deserialize;
use crate::deser;

#[derive(Debug, Clone, Deserialize)]
pub struct JwtConfig {
    #[serde(rename = "jwt_secret")]
    pub secret: String,
    /// Note: preserving the original Python field name typo "JWT_ALGORITH"
    #[serde(rename = "jwt_algorith")]
    pub algorithm: String,
    #[serde(rename = "jwt_expired", deserialize_with = "deser::i64_from_str")]
    pub expired_seconds: i64,
    #[serde(rename = "jwt_refresh", default = "default_jwt_refresh", deserialize_with = "deser::i64_from_str")]
    pub refresh_seconds: i64,
    #[serde(rename = "jwt_active", deserialize_with = "deser::bool_from_str")]
    pub active: bool,
    #[serde(rename = "api_gateway_jwt_active", deserialize_with = "deser::bool_from_str")]
    pub api_gateway_active: bool,
}

fn default_jwt_refresh() -> i64 { 604_800 }
