use serde::Deserialize;
use crate::deser;

#[derive(Debug, Clone, Deserialize)]
pub struct ElasticsearchConfig {
    // Primary AI ES cluster
    #[serde(rename = "es_ai_host")]
    pub ai_host: String,
    #[serde(rename = "es_ai_port", deserialize_with = "deser::u16_from_str")]
    pub ai_port: u16,
    #[serde(rename = "es_ai_username")]
    pub ai_username: String,
    #[serde(rename = "es_ai_password")]
    pub ai_password: String,
    #[serde(rename = "es_ai_81_host")]
    pub ai_81_host: String,
    #[serde(rename = "es_ai_81_port", deserialize_with = "deser::u16_from_str")]
    pub ai_81_port: u16,

    // AI indices
    #[serde(rename = "es_ai_index_gateway")]
    pub ai_index_gateway: String,
    #[serde(rename = "es_ai_index_gateway_pattern")]
    pub ai_index_gateway_pattern: String,
    #[serde(rename = "es_ai_index_log_activity")]
    pub ai_index_log_activity: String,
    #[serde(rename = "es_ai_index_log_wa_ai")]
    pub ai_index_log_wa_ai: String,
    #[serde(rename = "es_ai_index_base_ministry", default)]
    pub ai_index_base_ministry: String,
    #[serde(rename = "es_ai_index_knowledge_widget")]
    pub ai_index_knowledge_widget: String,
    #[serde(rename = "es_ai_index_base_ttw")]
    pub ai_index_base_ttw: String,

    // Log ES cluster
    #[serde(rename = "es_log_host")]
    pub log_host: String,
    #[serde(rename = "es_log_port", deserialize_with = "deser::u16_from_str")]
    pub log_port: u16,
    #[serde(rename = "es_log_username")]
    pub log_username: String,
    #[serde(rename = "es_log_password")]
    pub log_password: String,
    #[serde(rename = "es_index_log_stellar_ext")]
    pub index_log_stellar_ext: String,

    // Percolator ES cluster
    #[serde(rename = "es_percolator_host")]
    pub percolator_host: String,
    #[serde(rename = "es_percolator_port", deserialize_with = "deser::u16_from_str")]
    pub percolator_port: u16,
    #[serde(rename = "es_percolator_username")]
    pub percolator_username: String,
    #[serde(rename = "es_percolator_password")]
    pub percolator_password: String,
    #[serde(rename = "es_percolator_index_ai")]
    pub percolator_index_ai: String,
    #[serde(rename = "es_percolator_index_icid")]
    pub percolator_index_icid: String,
}
