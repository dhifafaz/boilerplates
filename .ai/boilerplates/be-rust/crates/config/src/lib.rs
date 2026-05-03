pub mod deser;
pub mod elasticsearch_config;
pub mod feature_flags;
pub mod jwt_config;
pub mod kafka_config;
pub mod mongo_collections;
pub mod postgresql_config;
pub mod rabbitmq_config;
pub mod redis_config;
pub mod s3_config;

use serde::Deserialize;

pub use elasticsearch_config::ElasticsearchConfig;
pub use feature_flags::FeatureFlags;
pub use jwt_config::JwtConfig;
pub use kafka_config::KafkaConfig;
pub use mongo_collections::MongoCollections;
pub use postgresql_config::PostgresqlConfig;
pub use rabbitmq_config::RabbitMqConfig;
pub use redis_config::RedisConfig;
pub use s3_config::S3Config;

// ---------------------------------------------------------------------------
// Top-level application configuration
// ---------------------------------------------------------------------------

/// Root configuration struct — nested, grouped by service.
///
/// Replaces the Python `BaseSetting` monolith. Loaded from environment
/// variables via the `config` crate (compatible with `.env` files).
#[derive(Debug, Clone, Deserialize)]
pub struct AppConfig {
    // MongoDB connection
    #[serde(rename = "mongo_uri")]
    pub mongo_uri: String,
    #[serde(rename = "mongo_db")]
    pub mongo_db: String,
    #[serde(rename = "mongo_db_deployed")]
    pub mongo_db_deployed: String,
    #[serde(rename = "mongo_db_regen")]
    pub mongo_db_regen: String,
    #[serde(rename = "mongo_main_db")]
    pub mongo_main_db: String,
    #[serde(rename = "mongo_db_icid")]
    pub mongo_db_icid: String,
    #[serde(rename = "mongo_db_vortex")]
    pub mongo_db_vortex: String,
    #[serde(rename = "use_main_mongo_db", default)]
    pub use_main_mongo_db: bool,
    #[serde(rename = "main_mongo_uri", default)]
    pub main_mongo_uri: Option<String>,
    #[serde(rename = "main_mongo_db", default)]
    pub main_mongo_db: Option<String>,

    // Nested sub-configs (flattened — fields are read from the same env namespace)
    #[serde(flatten)]
    pub collections: MongoCollections,
    #[serde(flatten)]
    pub redis: RedisConfig,
    #[serde(flatten)]
    pub elasticsearch: ElasticsearchConfig,
    #[serde(flatten)]
    pub kafka: KafkaConfig,
    #[serde(flatten)]
    pub rabbitmq: RabbitMqConfig,
    #[serde(flatten)]
    pub s3: S3Config,
    #[serde(flatten)]
    pub jwt: JwtConfig,
    #[serde(flatten)]
    pub postgresql: PostgresqlConfig,
    #[serde(flatten)]
    pub feature_flags: FeatureFlags,

    // Beanstalk
    #[serde(rename = "beanstalk_host")]
    pub beanstalk_host: String,
    #[serde(rename = "beanstalk_port")]
    pub beanstalk_port: u16,
    #[serde(rename = "beanstalk_ttr")]
    pub beanstalk_ttr: u32,
    #[serde(rename = "beanstalk_tube_cache")]
    pub beanstalk_tube_cache: String,
    #[serde(rename = "beanstalk_quick_report")]
    pub beanstalk_quick_report: String,
    #[serde(rename = "beanstalk_tube_document_generator")]
    pub beanstalk_tube_document_generator: String,
    #[serde(rename = "beanstalk_tube_deployment_icid")]
    pub beanstalk_tube_deployment_icid: String,
    #[serde(rename = "beanstalk_tube_event_reminder", default = "default_event_reminder_tube")]
    pub beanstalk_tube_event_reminder: String,
    #[serde(rename = "beanstalk_tube_download_manager")]
    pub beanstalk_tube_download_manager: String,

    // Qdrant
    #[serde(rename = "qdrant_ph_host")]
    pub qdrant_ph_host: String,
    #[serde(rename = "qdrant_ph_port")]
    pub qdrant_ph_port: u16,
    #[serde(rename = "qdrant_ph_api_key")]
    pub qdrant_ph_api_key: String,
    #[serde(rename = "qdrant_bt_host")]
    pub qdrant_bt_host: String,
    #[serde(rename = "qdrant_bt_port")]
    pub qdrant_bt_port: u16,
    #[serde(rename = "qdrant_bt_api_key")]
    pub qdrant_bt_api_key: String,
    #[serde(rename = "embedding_model")]
    pub embedding_model: String,
    #[serde(rename = "qdrant_collection_name")]
    pub qdrant_collection_name: String,

    // Encryption
    #[serde(rename = "enc_secret")]
    pub enc_secret: String,
    #[serde(rename = "enc_secret_permission")]
    pub enc_secret_permission: String,

    // Server
    #[serde(rename = "base_response_case", default = "default_camel_case")]
    pub base_response_case: String,
    #[serde(rename = "max_threads_workers", default = "default_max_workers")]
    pub max_workers: usize,
    #[serde(rename = "rate_limit", default = "default_rate_limit")]
    pub rate_limit: u64,
    #[serde(rename = "rate_limit_window", default = "default_rate_window")]
    pub rate_limit_window: u64,
    #[serde(rename = "enabled_routers", default)]
    pub enabled_routers: String,
    #[serde(rename = "account_lock_time", default = "default_account_lock_time")]
    pub account_lock_time: u64,
    #[serde(rename = "account_fail_limit", default = "default_account_fail_limit")]
    pub account_fail_limit: u32,
    #[serde(rename = "default_setting_id")]
    pub default_setting_id: String,
    #[serde(rename = "ws_receive_text_timeout")]
    pub ws_receive_text_timeout: u64,
    #[serde(rename = "base_llm_model")]
    pub base_llm_model: String,

    // External services
    #[serde(rename = "stellar_base_url")]
    pub stellar_base_url: String,
    #[serde(rename = "document_knowlage_api")]
    pub document_knowledge_api: String,
    #[serde(rename = "geoserver_basepath_api")]
    pub geoserver_basepath_api: String,
    #[serde(rename = "base_url_wikipedia_basic")]
    pub base_url_wikipedia_basic: String,
    #[serde(rename = "base_url_wikipedia")]
    pub base_url_wikipedia: String,
    #[serde(rename = "nominatim_url")]
    pub nominatim_url: String,
    #[serde(rename = "smart_crawler_url")]
    pub smart_crawler_url: String,
    #[serde(rename = "clustering_url")]
    pub clustering_url: String,
    #[serde(rename = "ams_sc_account_base_url")]
    pub ams_sc_account_base_url: String,
    #[serde(rename = "chat_canvas_base_url", default = "default_chat_canvas_url")]
    pub chat_canvas_base_url: String,

    // Systia integration
    #[serde(rename = "svc_systia_integration", default)]
    pub svc_systia_integration: String,
    #[serde(rename = "systia_integration_token", default)]
    pub systia_integration_token: String,

    // External auth
    #[serde(rename = "google_client_id", default)]
    pub google_client_id: Option<String>,
    #[serde(rename = "google_client_secret", default)]
    pub google_client_secret: Option<String>,
    #[serde(rename = "app_id", default)]
    pub app_id: Option<String>,
    #[serde(rename = "openai_api_key")]
    pub openai_api_key: String,
    #[serde(rename = "login_method", default)]
    pub login_method: Option<String>,
    #[serde(rename = "login_api_url", default)]
    pub login_api_url: Option<String>,
    #[serde(rename = "mongo_user_external", default = "default_user_external")]
    pub mongo_user_external: String,

    // Paths
    #[serde(rename = "salt_custom_analytic")]
    pub salt_custom_analytic: String,
    #[serde(rename = "base_path_custom_analytic")]
    pub base_path_custom_analytic: String,
    #[serde(rename = "base_path_temporary_file")]
    pub base_path_temporary_file: String,

    // Metadata
    #[serde(rename = "copyright", default = "default_copyright")]
    pub copyright: String,
}

// ---------------------------------------------------------------------------
// Loading
// ---------------------------------------------------------------------------

impl AppConfig {
    /// Load configuration from environment variables.
    ///
    /// Tries `dotenvy::dotenv()` first. If it fails (e.g. passwords containing
    /// `$digit` like `Q3Sh0wc4$32k24` trigger dotenvy's variable-expansion
    /// parser and cause an error), falls back to a simple literal parser that
    /// treats every character — including `$` — as plain text.
    ///
    /// Uses `envy` which matches env var names directly to `#[serde(rename)]`
    /// attributes — no case conversion, so `MONGO_URI` stays `MONGO_URI`.
    pub fn from_env() -> Result<Self, envy::Error> {
        // Always run our literal parser first so values with `$digit` sequences
        // (e.g. passwords like `Q3Sh0wc4$32k24`) are loaded before dotenvy
        // tries to expand them.  Only sets vars that aren't already in the env.
        load_dotenv_literal(".env");
        // dotenvy runs second; it will override only vars not yet set.
        // We ignore its return value — if it chokes on a `$digit`, the literal
        // parser above already covered that line.
        let _ = dotenvy::dotenv();
        envy::from_env::<Self>()
    }
}

/// Simple `.env` loader that treats every character as a literal — no `$var`
/// expansion, no backslash escapes.  Only called when dotenvy fails.
fn load_dotenv_literal(path: &str) {
    let Ok(content) = std::fs::read_to_string(path) else { return };
    for line in content.lines() {
        let line = line.trim();
        // Skip blank lines and comments.
        if line.is_empty() || line.starts_with('#') {
            continue;
        }
        let Some((key, value)) = line.split_once('=') else { continue };
        let key = key.trim();
        let value = strip_dotenv_quotes(value.trim());
        // Only set if not already present in the real environment.
        if !key.is_empty() && std::env::var(key).is_err() {
            // SAFETY: single-threaded startup; no other threads reading env yet.
            #[allow(deprecated)]
            unsafe { std::env::set_var(key, value) };
        }
    }
}

/// Strip a matching pair of surrounding `"..."` or `'...'` from an env value.
fn strip_dotenv_quotes(s: &str) -> &str {
    if s.len() >= 2 {
        let b = s.as_bytes();
        if (b[0] == b'"' && b[s.len() - 1] == b'"')
            || (b[0] == b'\'' && b[s.len() - 1] == b'\'')
        {
            return &s[1..s.len() - 1];
        }
    }
    s
}

// ---------------------------------------------------------------------------
// Default helpers
// ---------------------------------------------------------------------------

fn default_event_reminder_tube() -> String { "event-reminder".to_string() }
fn default_camel_case() -> String { "camelCase".to_string() }
fn default_max_workers() -> usize { 64 }
fn default_rate_limit() -> u64 { 100_000 }
fn default_rate_window() -> u64 { 60 }
fn default_account_lock_time() -> u64 { 600 }
fn default_account_fail_limit() -> u32 { 5 }
fn default_chat_canvas_url() -> String { "http://127.0.0.1:9983".to_string() }
fn default_user_external() -> String { "user_external".to_string() }
fn default_copyright() -> String {
    "Copyright (c) 2023 eBdesk Teknologi. All Rights Reserved.".to_string()
}
