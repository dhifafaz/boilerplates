use serde::Deserialize;
use crate::deser;

#[derive(Debug, Clone, Deserialize)]
pub struct KafkaConfig {
    #[serde(rename = "kafka_cluster")]
    pub cluster: String,
    #[serde(rename = "kafka_cluster_bt")]
    pub cluster_bt: String,
    #[serde(rename = "kafka_server")]
    pub server: String,
    #[serde(rename = "kafka_max_request", deserialize_with = "deser::i32_from_str")]
    pub max_request: i32,

    // Topics
    #[serde(rename = "kafka_topic_log")]
    pub topic_log: String,
    #[serde(rename = "kafka_topic_widget_log")]
    pub topic_widget_log: String,
    #[serde(rename = "kafka_topic_data_manager_log")]
    pub topic_data_manager_log: String,
    #[serde(rename = "kafka_topic_api_gateway")]
    pub topic_api_gateway: String,
    #[serde(rename = "kafka_topic_stellar_feedback")]
    pub topic_stellar_feedback: String,
    #[serde(rename = "kafka_topic_file_extraction")]
    pub topic_file_extraction: String,
}
