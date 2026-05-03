use serde::Deserialize;

/// All MongoDB collection name mappings.
///
/// Each field reads a `MONGO_COLLECTION_*` environment variable.
/// Mirrors the Python `BaseSetting.MONGO_COLLECTION_*` fields exactly.
#[derive(Debug, Clone, Deserialize)]
pub struct MongoCollections {
    #[serde(rename = "mongo_collection_dashboard")]
    pub dashboard: String,
    #[serde(rename = "mongo_collection_menu")]
    pub menu: String,
    #[serde(rename = "mongo_collection_widget")]
    pub widget: String,
    #[serde(rename = "mongo_collection_workspace")]
    pub workspace: String,
    #[serde(rename = "mongo_collection_workspace_feature_sharing")]
    pub workspace_feature_sharing: String,
    #[serde(rename = "mongo_collection_user")]
    pub user: String,
    #[serde(rename = "mongo_collection_role")]
    pub role: String,
    #[serde(rename = "mongo_collection_agent")]
    pub agent: String,
    #[serde(rename = "mongo_collection_skill")]
    pub skill: String,
    #[serde(rename = "mongo_collection_icon")]
    pub icon: String,
    #[serde(rename = "mongo_collection_marker_image")]
    pub marker_image: String,
    #[serde(rename = "mongo_collection_workflow")]
    pub workflow: String,
    #[serde(rename = "mongo_collection_model_config")]
    pub model_config: String,
    #[serde(rename = "mongo_collection_visualization")]
    pub visualization: String,
    #[serde(rename = "mongo_collection_connection")]
    pub connection: String,
    #[serde(rename = "mongo_collection_cache")]
    pub cache: String,
    #[serde(rename = "mongo_collection_chat")]
    pub chat: String,
    #[serde(rename = "mongo_collection_chat_conversation")]
    pub chat_conversation: String,
    #[serde(rename = "mongo_collection_chat_bookmark")]
    pub chat_bookmark: String,
    #[serde(rename = "mongo_collection_chat_shared")]
    pub chat_shared: String,
    #[serde(rename = "mongo_collection_chat_feedback")]
    pub chat_feedback: String,
    #[serde(rename = "mongo_collection_query_catalog")]
    pub query_catalog: String,
    #[serde(rename = "mongo_collection_query")]
    pub query: String,
    #[serde(rename = "mongo_collection_query_alias")]
    pub query_alias: String,
    #[serde(rename = "mongo_collection_color_theme")]
    pub color_theme: String,
    #[serde(rename = "mongo_collection_log")]
    pub log: String,
    #[serde(rename = "mongo_collection_upload")]
    pub upload: String,
    #[serde(rename = "mongo_collection_quick_report")]
    pub quick_report: String,
    #[serde(rename = "mongo_collection_download_manager")]
    pub download_manager: String,
    #[serde(rename = "mongo_collection_elastic_update_history")]
    pub elastic_update_history: String,
    #[serde(rename = "mongo_collection_maps")]
    pub maps: String,
    #[serde(rename = "mongo_collection_maps_layer")]
    pub maps_layer: String,
    #[serde(rename = "mongo_collection_maps_layer_catalog")]
    pub maps_layer_catalog: String,
    #[serde(rename = "mongo_collection_maps_layer_draw")]
    pub maps_layer_draw: String,
    #[serde(rename = "mongo_collection_maps_odm")]
    pub maps_odm: String,
    #[serde(rename = "mongo_collection_map_group", default = "default_tactical_map_group")]
    pub map_group: String,
    #[serde(rename = "mongo_collection_generated_document")]
    pub generated_document: String,
    #[serde(rename = "mongo_collection_config")]
    pub config: String,
    #[serde(rename = "mongo_collection_topic")]
    pub topic: String,
    #[serde(rename = "mongo_collection_topic_comparison")]
    pub topic_comparison: String,
    #[serde(rename = "mongo_collection_topic_indicator")]
    pub topic_indicator: String,
    #[serde(rename = "mongo_collection_topic_network")]
    pub topic_network: String,
    #[serde(rename = "mongo_collection_api_gateway")]
    pub api_gateway: String,
    #[serde(rename = "mongo_collection_client")]
    pub client: String,
    #[serde(rename = "mongo_collection_knowledge_folder")]
    pub knowledge_folder: String,
    #[serde(rename = "mongo_collection_data_management")]
    pub data_management: String,
    #[serde(rename = "mongo_collection_management_data_management")]
    pub management_data_management: String,
    #[serde(rename = "mongo_collection_group")]
    pub group: String,
    #[serde(rename = "mongo_collection_connection_group")]
    pub connection_group: String,
    #[serde(rename = "mongo_collection_agent_mention")]
    pub agent_mention: String,
    #[serde(rename = "mongo_collection_position")]
    pub position: String,
    #[serde(rename = "mongo_collection_settings")]
    pub settings: String,
    #[serde(rename = "mongo_collection_smtp")]
    pub smtp: String,
    #[serde(rename = "mongo_collection_setting")]
    pub setting: String,
    #[serde(rename = "mongo_collection_organization")]
    pub organization: String,
    #[serde(rename = "mongo_collection_workspace_integration")]
    pub workspace_integration: String,
    #[serde(rename = "mongo_collection_user_integration")]
    pub user_integration: String,
    #[serde(rename = "mongo_collection_icid_deployment")]
    pub icid_deployment: String,
    #[serde(rename = "mongo_collection_ai_project")]
    pub ai_project: String,
    #[serde(rename = "mongo_collection_ai_chat")]
    pub ai_chat: String,
    #[serde(rename = "mongo_collection_ai_chat_feature")]
    pub ai_chat_feature: String,
    #[serde(rename = "mongo_collection_ai_persona")]
    pub ai_persona: String,
    #[serde(rename = "mongo_collection_ai_style")]
    pub ai_style: String,
    #[serde(rename = "mongo_collection_ai_mode", default = "default_ai_mode")]
    pub ai_mode: String,
    #[serde(rename = "mongo_collection_ai_reporter")]
    pub ai_reporter: String,
    #[serde(rename = "mongo_collection_ai_api")]
    pub ai_api: String,
    #[serde(rename = "mongo_collection_ai_database")]
    pub ai_database: String,
    #[serde(rename = "mongo_collection_ai_stellar_client_config")]
    pub ai_stellar_client_config: String,
    #[serde(rename = "mongo_collection_network_graph")]
    pub network_graph: String,
    #[serde(rename = "mongo_collection_network_galaxy")]
    pub network_galaxy: String,
    #[serde(rename = "mongo_collection_sc_account")]
    pub sc_account: String,
    #[serde(rename = "mongo_collection_sc_account_dashboard")]
    pub sc_account_dashboard: String,
    #[serde(rename = "mongo_collection_sc_account_group")]
    pub sc_account_group: String,
    #[serde(rename = "mongo_collection_data_source")]
    pub data_source: String,
    #[serde(rename = "mongo_collection_user_status")]
    pub user_status: String,
    #[serde(rename = "mongo_collection_active_users")]
    pub active_users: String,
    #[serde(rename = "mongo_collection_shareability")]
    pub shareability: String,
    #[serde(rename = "mongo_collection_shareability_member")]
    pub shareability_member: String,
    #[serde(rename = "mongo_collection_shareability_member_organization")]
    pub shareability_member_organization: String,
    #[serde(rename = "mongo_collection_shareability_workspace")]
    pub shareability_workspace: String,
    #[serde(rename = "mongo_collection_shareability_with_dashboard")]
    pub shareability_with_dashboard: String,
    #[serde(rename = "mongo_collection_user_workspace")]
    pub user_workspace: String,
    #[serde(rename = "mongo_collection_permission")]
    pub permission: String,
    #[serde(rename = "mongo_collection_user_with_workspace_integration_detail")]
    pub user_with_workspace_integration_detail: String,
    #[serde(rename = "mongo_collection_percolator_sharing_organization")]
    pub percolator_sharing_organization: String,
    #[serde(rename = "mongo_collection_percolator_sharing_client")]
    pub percolator_sharing_client: String,
    #[serde(rename = "mongo_collection_api_notification")]
    pub api_notification: String,
    #[serde(rename = "mongo_collection_organization_integration")]
    pub organization_integration: String,
    #[serde(rename = "mongo_collection_license")]
    pub license: String,
    #[serde(rename = "mongo_collection_documents")]
    pub documents: String,
    #[serde(rename = "mongo_collection_documents_knowledge_category")]
    pub documents_knowledge_category: String,
    #[serde(rename = "mongo_collection_global_variable")]
    pub global_variable: String,
    #[serde(rename = "mongo_collection_user_filter")]
    pub user_filter: String,
    #[serde(rename = "mongo_collection_task", default = "default_task")]
    pub task: String,
    #[serde(rename = "mongo_collection_notes_ai", default = "default_notes_ai")]
    pub notes_ai: String,
    #[serde(rename = "mongo_collection_hook", default = "default_hooks")]
    pub hook: String,
    #[serde(rename = "mongo_collection_subscribe")]
    pub subscribe: String,
    #[serde(rename = "mongo_collection_event_reminder", default = "default_event_reminder")]
    pub event_reminder: String,
    #[serde(rename = "mongo_collection_event_recipients", default = "default_event_recipients")]
    pub event_recipients: String,
    #[serde(rename = "mongo_collection_contacts", default = "default_contacts")]
    pub contacts: String,
    #[serde(rename = "mongo_collection_message_template", default = "default_message_template")]
    pub message_template: String,
    #[serde(rename = "mongo_collection_message_history", default = "default_message_history")]
    pub message_history: String,
    #[serde(rename = "mongo_collection_kubernetes_certificates", default = "default_kubernetes_certificates")]
    pub kubernetes_certificates: String,
    #[serde(rename = "mongo_collection_comvis_config", default = "default_comvis_config")]
    pub comvis_config: String,
    #[serde(rename = "mongo_collection_coms_chat")]
    pub coms_chat: String,
    #[serde(rename = "mongo_collection_coms_chat_messages")]
    pub coms_chat_messages: String,
    #[serde(rename = "mongo_collection_coms_calls")]
    pub coms_calls: String,
    #[serde(rename = "mongo_collection_dataset")]
    pub dataset: String,
    #[serde(rename = "mongo_collection_campaign_ticket")]
    pub campaign_ticket: String,
    #[serde(rename = "mongo_collection_media_tiering_job", default = "default_media_tiering_job")]
    pub media_tiering_job: Option<String>,
    #[serde(rename = "mongo_collection_report_analytics", default = "default_report_analytic")]
    pub report_analytics: Option<String>,
    #[serde(rename = "mongo_collection_data_to_cluster", default = "default_data_to_cluster")]
    pub data_to_cluster: Option<String>,
    #[serde(rename = "mongo_collection_share")]
    pub share: String,
    #[serde(rename = "mongo_collection_survey")]
    pub survey: String,
    #[serde(rename = "mongo_collection_survey_sections")]
    pub survey_sections: String,
    #[serde(rename = "mongo_collection_shortlinks")]
    pub shortlinks: String,
    #[serde(rename = "mongo_collection_instagram_account")]
    pub instagram_account: String,
    #[serde(rename = "mongo_collection_ticket_account")]
    pub ticket_account: String,
    #[serde(rename = "mongo_collection_folder_last_share_history")]
    pub folder_last_share_history: String,
    #[serde(rename = "mongo_collection_comparison")]
    pub comparison: String,
    #[serde(rename = "mongo_collection_dashboard_duplication")]
    pub dashboard_duplication: String,
}

// Default value functions
fn default_tactical_map_group() -> String { "tactical_map_group".to_string() }
fn default_ai_mode() -> String { "ai_mode".to_string() }
fn default_task() -> String { "task".to_string() }
fn default_notes_ai() -> String { "notes_ai".to_string() }
fn default_hooks() -> String { "hooks".to_string() }
fn default_event_reminder() -> String { "event_reminder".to_string() }
fn default_event_recipients() -> String { "event_recipients".to_string() }
fn default_contacts() -> String { "contacts".to_string() }
fn default_message_template() -> String { "message_template".to_string() }
fn default_message_history() -> String { "message_history".to_string() }
fn default_kubernetes_certificates() -> String { "kubernetes_certificates".to_string() }
fn default_comvis_config() -> String { "comvis_config".to_string() }
fn default_media_tiering_job() -> Option<String> { Some("media_tiering_job".to_string()) }
fn default_report_analytic() -> Option<String> { Some("report_analytic".to_string()) }
fn default_data_to_cluster() -> Option<String> { Some("icid_data_to_cluster".to_string()) }
