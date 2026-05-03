use serde::Deserialize;
use crate::deser;

#[derive(Debug, Clone, Deserialize)]
pub struct RedisConfig {
    #[serde(rename = "redis_host")]
    pub host: String,
    #[serde(rename = "redis_port", deserialize_with = "deser::u16_from_str")]
    pub port: u16,
    #[serde(rename = "redis_password")]
    pub password: String,
    #[serde(rename = "redis_db", deserialize_with = "deser::u8_from_str")]
    pub db: u8,
    #[serde(rename = "redis_db_config_handler", deserialize_with = "deser::u8_from_str")]
    pub db_config_handler: u8,
    #[serde(rename = "redis_expired_config_handler", deserialize_with = "deser::i64_from_str")]
    pub expired_config_handler: i64,
    #[serde(rename = "redis_hash_dashboard")]
    pub hash_dashboard: String,
    #[serde(rename = "redis_hash_cache")]
    pub hash_cache: String,
    #[serde(rename = "redis_hash_chat")]
    pub hash_chat: String,
    #[serde(rename = "redis_hash_llm")]
    pub hash_llm: String,
    #[serde(rename = "redis_prefix_dashboard")]
    pub prefix_dashboard: String,

    // AI Assistant redis (separate instance)
    #[serde(rename = "redis_host_ai_assistant", default = "default_ai_host")]
    pub ai_assistant_host: String,
    #[serde(rename = "redis_port_ai_assistant", default = "default_ai_port", deserialize_with = "deser::u16_from_str")]
    pub ai_assistant_port: u16,
    #[serde(rename = "redis_password_ai_assistant", default)]
    pub ai_assistant_password: String,
    #[serde(rename = "redis_db_ai_assistant", default = "default_ai_db", deserialize_with = "deser::u8_from_str")]
    pub ai_assistant_db: u8,
}

fn default_ai_host() -> String { "127.0.0.1".to_string() }
fn default_ai_port() -> u16 { 6379 }
fn default_ai_db() -> u8 { 5 }
