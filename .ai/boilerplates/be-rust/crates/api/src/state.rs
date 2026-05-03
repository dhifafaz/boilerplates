use std::sync::Arc;

use be_config::AppConfig;

/// Application state shared across all Axum handlers.
///
/// Wraps `AppConfig` in an `Arc` for zero-cost cloning into handler
/// extractors.  Will be extended with DB pool handles in Phase 2.
#[derive(Clone)]
pub struct AppState {
    /// Config — `None` when running in dev/scaffold mode without a `.env`.
    pub config: Option<Arc<AppConfig>>,
}

impl AppState {
    /// Full production constructor (needs a loaded `AppConfig`).
    pub fn new(config: AppConfig) -> Self {
        Self {
            config: Some(Arc::new(config)),
        }
    }
}

/// Allow `State<AppState>` to be used with `JwtBearer` extractor.
/// Panics in dev_mode — only safe when config is loaded.
impl AsRef<Arc<AppConfig>> for AppState {
    fn as_ref(&self) -> &Arc<AppConfig> {
        self.config
            .as_ref()
            .expect("AppConfig not loaded — use AppState::new() with a full config")
    }
}
