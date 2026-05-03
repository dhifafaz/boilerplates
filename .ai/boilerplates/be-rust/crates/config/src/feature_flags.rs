use serde::Deserialize;
use crate::deser;

#[derive(Debug, Clone, Deserialize)]
pub struct FeatureFlags {
    #[serde(rename = "is_be_app", default, deserialize_with = "deser::bool_from_str")]
    pub is_be_app: bool,
    #[serde(rename = "is_be_app_prod", default, deserialize_with = "deser::bool_from_str")]
    pub is_be_app_prod: bool,
    #[serde(rename = "load_config_handler", default = "default_true", deserialize_with = "deser::bool_from_str")]
    pub load_config_handler: bool,
    #[serde(rename = "enc_active", default, deserialize_with = "deser::bool_from_str")]
    pub encryption_active: bool,
    #[serde(rename = "systia_integration", default, deserialize_with = "deser::bool_from_str")]
    pub systia_integration: bool,
    #[serde(rename = "use_old_topic_query", default, deserialize_with = "deser::bool_from_str")]
    pub use_old_topic_query: bool,
}

fn default_true() -> bool { true }
