use serde::Deserialize;

#[derive(Debug, Clone, Deserialize)]
pub struct PostgresqlConfig {
    // Catalog DB connection
    #[serde(rename = "pg_catalog_host")]
    pub catalog_host: String,
    #[serde(rename = "pg_catalog_port")]
    pub catalog_port: String,
    #[serde(rename = "pg_catalog_username")]
    pub catalog_username: String,
    #[serde(rename = "pg_catalog_password")]
    pub catalog_password: String,
    #[serde(rename = "pg_catalog_database")]
    pub catalog_database: String,

    // Tactical (PostGIS) database
    #[serde(rename = "tactical_postgresql_url", default)]
    pub tactical_url: Option<String>,
    #[serde(rename = "tactical_postgresql_schema_public", default = "default_public")]
    pub tactical_schema_public: String,
    #[serde(rename = "tactical_postgresql_table_comvis", default = "default_comvis")]
    pub tactical_table_comvis: String,
    #[serde(rename = "tactical_postgresql_table_map_draw", default = "default_maps_draw")]
    pub tactical_table_map_draw: String,
    #[serde(rename = "tactical_postgresql_table_comvis_zone", default = "default_comvis_zone")]
    pub tactical_table_comvis_zone: String,

    // Stellar credit database
    #[serde(rename = "stellar_credit_postgresql_url", default)]
    pub stellar_credit_url: Option<String>,

    // Ticket database
    #[serde(rename = "ticket_postgresql_url")]
    pub ticket_url: String,
    #[serde(rename = "ticket_postgresql_table_ticket")]
    pub ticket_table_ticket: String,
    #[serde(rename = "ticket_postgresql_table_user")]
    pub ticket_table_user: String,
    #[serde(rename = "ticket_postgresql_table_messeges")]
    pub ticket_table_messages: String,
}

fn default_public() -> String { "public".to_string() }
fn default_comvis() -> String { "comvis".to_string() }
fn default_maps_draw() -> String { "maps_draw".to_string() }
fn default_comvis_zone() -> String { "comvis_zone".to_string() }
