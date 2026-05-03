use serde::{Deserialize, Serialize};
use utoipa::ToSchema;

// ---------------------------------------------------------------------------
// Core login / auth DTOs
// ---------------------------------------------------------------------------

/// `POST /auth/login` — login request.
///
/// Mirrors Python's `AuthDTO` (all fields optional to support multiple flows:
/// email+password, Keycloak authorization_code, etc.).
#[derive(Debug, Clone, Deserialize, Serialize, ToSchema, Default)]
#[serde(rename_all = "camelCase")]
pub struct AuthDto {
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub client_id: Option<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub redirect_url: Option<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub authorization_code: Option<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub email: Option<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub password: Option<String>,
}

// ---------------------------------------------------------------------------
// Google SSO DTOs
// ---------------------------------------------------------------------------

#[derive(Debug, Clone, Deserialize, Serialize, ToSchema)]
#[serde(rename_all = "camelCase")]
pub struct GoogleSsoRequest {
    pub code: String,
    pub redirect_uri: String,
}

// ---------------------------------------------------------------------------
// Registration DTOs
// ---------------------------------------------------------------------------

#[derive(Debug, Clone, Deserialize, Serialize, ToSchema, Default)]
#[serde(rename_all = "camelCase")]
pub struct RegisterDto {
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub fullname: Option<String>,
    pub username: String,
    pub email: String,
    pub password: String,
    pub phone: String,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub workspace_id: Option<String>,
    #[serde(default, skip_serializing_if = "Option::is_none", rename = "dasboardId")]
    pub dashboard_id: Option<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub additional: Option<serde_json::Value>,
}

#[derive(Debug, Clone, Deserialize, Serialize, ToSchema)]
#[serde(rename_all = "camelCase")]
pub struct RegisterOtpDto {
    #[serde(flatten)]
    #[schema(inline)]
    pub register: RegisterDto,
    pub otp: String,
}

// ---------------------------------------------------------------------------
// Password-reset DTOs
// ---------------------------------------------------------------------------

#[derive(Debug, Clone, Deserialize, Serialize, ToSchema)]
#[serde(rename_all = "camelCase")]
pub struct RequestChangeDto {
    pub email: String,
}

#[derive(Debug, Clone, Deserialize, Serialize, ToSchema)]
#[serde(rename_all = "camelCase")]
pub struct ChangePasswordDto {
    pub new_password: String,
    pub token: String,
}

#[derive(Debug, Clone, Deserialize, Serialize, ToSchema)]
#[serde(rename_all = "camelCase")]
pub struct ChangePasswordOtpDto {
    pub new_password: String,
    pub otp: String,
}

// ---------------------------------------------------------------------------
// OTP / Email verification DTOs
// ---------------------------------------------------------------------------

#[derive(Debug, Clone, Deserialize, Serialize, ToSchema)]
pub struct OtpDto {
    pub otp: String,
    pub email: String,
}

#[derive(Debug, Clone, Deserialize, Serialize, ToSchema)]
pub struct VerifyEmailDto {
    pub url: String,
    pub email: String,
}

#[derive(Debug, Clone, Deserialize, Serialize, ToSchema)]
pub struct RequestVerifyEmailDto {
    pub email: String,
}

// ---------------------------------------------------------------------------
// Two-factor DTOs
// ---------------------------------------------------------------------------

#[derive(Debug, Clone, Deserialize, Serialize, ToSchema)]
#[serde(rename_all = "camelCase")]
pub struct GenerateTwoFactorDto {
    #[serde(default = "default_setting_id")]
    pub setting_id: String,
    pub email: String,
    pub password: String,
    /// `email` or `google_authenticator`
    #[serde(rename = "type")]
    pub kind: String,
}

fn default_setting_id() -> String {
    "8710ced8f700b9cb949760abd8a699218".to_string()
}

#[derive(Debug, Clone, Deserialize, Serialize, ToSchema)]
#[serde(rename_all = "camelCase")]
pub struct TwoFactorVerifyDto {
    pub session_token: String,
    pub otp: String,
}

#[derive(Debug, Clone, Deserialize, Serialize, ToSchema)]
#[serde(rename_all = "camelCase")]
pub struct TwoFactorResendDto {
    pub session_token: String,
}

// ---------------------------------------------------------------------------
// Response shapes
// ---------------------------------------------------------------------------

/// Login response `auth` field — matches Python's `token_response()`.
#[derive(Debug, Clone, Serialize, ToSchema)]
#[serde(rename_all = "camelCase")]
pub struct AuthToken {
    pub token: String,
    pub refresh_token: String,
    pub expire: String,
}
