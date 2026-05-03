pub mod auth;
pub mod user;

use std::sync::Arc;

use be_config::AppConfig;

pub use auth::{AuthService, TwoFactorService};
pub use user::UserService;

/// Shared application state holding config and DB client handles.
///
/// Passed to all services. Mirrors the Python `Services` singleton
/// but uses explicit dependency injection via `Arc`.
#[derive(Clone)]
pub struct ServiceContainer {
    pub config: Arc<AppConfig>,
}

impl ServiceContainer {
    pub fn new(config: Arc<AppConfig>) -> Self {
        Self { config }
    }
}
