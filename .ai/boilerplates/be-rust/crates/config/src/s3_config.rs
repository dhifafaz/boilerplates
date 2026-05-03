use serde::Deserialize;

#[derive(Debug, Clone, Deserialize)]
pub struct S3Config {
    #[serde(rename = "s3fs_key")]
    pub key: String,
    #[serde(rename = "s3fs_secret")]
    pub secret: String,
    #[serde(rename = "s3fs_end_point")]
    pub endpoint: String,
    #[serde(rename = "s3fs_path_agent")]
    pub path_agent: String,

    // Regen S3 (secondary)
    #[serde(rename = "s3fs_key_regen")]
    pub key_regen: String,
    #[serde(rename = "s3fs_secret_regen")]
    pub secret_regen: String,
    #[serde(rename = "s3fs_end_point_regen")]
    pub endpoint_regen: String,
    #[serde(rename = "s3fs_path_regen")]
    pub path_regen: String,
}
