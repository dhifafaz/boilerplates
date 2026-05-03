use serde::Deserialize;
use crate::deser;

#[derive(Debug, Clone, Deserialize)]
pub struct RabbitMqConfig {
    // Primary RMQ
    #[serde(rename = "rmq_host")]
    pub host: String,
    #[serde(rename = "rmq_port")]
    pub port: String,
    #[serde(rename = "rmq_user")]
    pub user: String,
    #[serde(rename = "rmq_pass")]
    pub pass: String,
    #[serde(rename = "rmq_vhost")]
    pub vhost: String,
    #[serde(rename = "rmq_heartbeat", default = "default_heartbeat", deserialize_with = "deser::u16_from_str")]
    pub heartbeat: u16,
    #[serde(rename = "rmq_exchange")]
    pub exchange: String,

    // AI RMQ
    #[serde(rename = "rmq_ai_host")]
    pub ai_host: String,
    #[serde(rename = "rmq_ai_port")]
    pub ai_port: String,
    #[serde(rename = "rmq_ai_user")]
    pub ai_user: String,
    #[serde(rename = "rmq_ai_pass")]
    pub ai_pass: String,

    // Percolator
    #[serde(rename = "rmq_perculator_vhost")]
    pub percolator_vhost: String,
    #[serde(rename = "rmq_perculator_queue")]
    pub percolator_queue: String,
    #[serde(rename = "rmq_perculator_exchange")]
    pub percolator_exchange: String,
    #[serde(rename = "rmq_perculator_routing_key")]
    pub percolator_routing_key: String,

    // Dataset
    #[serde(rename = "rmq_dataset_exchange")]
    pub dataset_exchange: String,
    #[serde(rename = "rmq_dataset_routing_key")]
    pub dataset_routing_key: String,

    // Notes AI
    #[serde(rename = "rmq_ai_notes_exchange", default = "default_notes_exchange")]
    pub ai_notes_exchange: String,
    #[serde(rename = "rmq_ai_notes_routing_key", default = "default_notes_routing_key")]
    pub ai_notes_routing_key: String,
    #[serde(rename = "rmq_ai_notes_queue", default = "default_notes_queue")]
    pub ai_notes_queue: String,

    // Ingest RMQ
    #[serde(rename = "rmq_ingest_host")]
    pub ingest_host: String,
    #[serde(rename = "rmq_ingest_port")]
    pub ingest_port: String,
    #[serde(rename = "rmq_ingest_vhost")]
    pub ingest_vhost: String,
    #[serde(rename = "rmq_ingest_username")]
    pub ingest_username: String,
    #[serde(rename = "rmq_ingest_password")]
    pub ingest_password: String,
    #[serde(rename = "rmq_ingest_exchange_backbone")]
    pub ingest_exchange_backbone: String,
    #[serde(rename = "rmq_ingest_queue_feature_duplication")]
    pub ingest_queue_feature_duplication: String,
    #[serde(rename = "rmq_ingest_routing_key_feature_duplication")]
    pub ingest_routing_key_feature_duplication: String,

    // Dagen
    #[serde(rename = "rmq_exchange_dagen", default = "default_dagen")]
    pub exchange_dagen: String,
    #[serde(rename = "rmq_routing_key_dagen_dashboard_job", default = "default_dagen_job")]
    pub routing_key_dagen_dashboard_job: String,

    // Network galaxy
    #[serde(rename = "rmq_network_galaxy_routing_key")]
    pub network_galaxy_routing_key: String,
}

fn default_heartbeat() -> u16 { 60 }
fn default_notes_exchange() -> String { "notes_ai".to_string() }
fn default_notes_routing_key() -> String { "notes_ai.routing_key".to_string() }
fn default_notes_queue() -> String { "notes_ai.processing".to_string() }
fn default_dagen() -> String { "dagen".to_string() }
fn default_dagen_job() -> String { "dashboard-jobs".to_string() }
