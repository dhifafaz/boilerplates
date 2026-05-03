use serde::{Deserialize, Serialize};
use utoipa::ToSchema;

/// Base query parameters for list/search endpoints.
///
/// Mirrors Python's `BaseFindDTO` from `source/dto/__init__.py`.
#[derive(Debug, Clone, Serialize, Deserialize, ToSchema)]
#[serde(rename_all = "camelCase")]
pub struct BaseFindDto {
    #[serde(default)]
    pub search: Option<String>,
    #[serde(default)]
    pub search_by: Vec<String>,
    #[serde(default)]
    pub operator: Option<String>,
    #[serde(default = "default_order_by")]
    pub order_by: String,
    #[serde(default = "default_order")]
    pub order: String,
    #[serde(default = "default_page")]
    pub page: i64,
    #[serde(default = "default_size")]
    pub size: i64,
    #[serde(default)]
    pub search_ignore_special: bool,
}

impl Default for BaseFindDto {
    fn default() -> Self {
        Self {
            search: None,
            search_by: Vec::new(),
            operator: None,
            order_by: "createdAt".to_string(),
            order: "desc".to_string(),
            page: 1,
            size: 10,
            search_ignore_special: false,
        }
    }
}

impl BaseFindDto {
    /// Compute the MongoDB skip value: `(page - 1) * size`.
    pub fn skip(&self) -> i64 {
        (self.page - 1) * self.size
    }

    /// Return 1 for ascending, -1 for descending (MongoDB sort convention).
    pub fn sort_direction(&self) -> i32 {
        if self.order.eq_ignore_ascii_case("asc") {
            1
        } else {
            -1
        }
    }
}

/// Extended query DTO with workspace/org scoping and filters.
///
/// Mirrors Python's `FindDTO(BaseFindDTO)`.
#[derive(Debug, Clone, Serialize, Deserialize, ToSchema)]
#[serde(rename_all = "camelCase")]
pub struct FindDto {
    #[serde(flatten)]
    #[schema(inline)]
    pub base: BaseFindDto,
    #[serde(default)]
    pub workspace_id: Option<String>,
    #[serde(default)]
    pub organization_id: Option<String>,
    #[serde(default)]
    #[schema(inline)]
    pub filters: Vec<FilterItem>,
}

impl Default for FindDto {
    fn default() -> Self {
        Self {
            base: BaseFindDto::default(),
            workspace_id: None,
            organization_id: None,
            filters: Vec::new(),
        }
    }
}

/// A single filter entry used in FindDTO queries.
#[derive(Debug, Clone, Serialize, Deserialize, ToSchema)]
#[serde(rename_all = "camelCase")]
pub struct FilterItem {
    pub field: String,
    pub value: serde_json::Value,
    #[serde(default)]
    pub operator: Option<String>,
}

/// DTO for log entries sent to Kafka.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct LogDto {
    #[serde(default)]
    pub user_id: Option<String>,
    #[serde(default)]
    pub workspace_id: Option<String>,
    #[serde(default)]
    pub action: Option<String>,
    #[serde(default)]
    pub module: Option<String>,
    #[serde(default)]
    pub detail: Option<serde_json::Value>,
}

fn default_order_by() -> String { "createdAt".to_string() }
fn default_order() -> String { "desc".to_string() }
fn default_page() -> i64 { 1 }
fn default_size() -> i64 { 10 }

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_skip_calculation() {
        let dto = BaseFindDto {
            page: 3,
            size: 10,
            ..Default::default()
        };
        assert_eq!(dto.skip(), 20);
    }

    #[test]
    fn test_sort_direction() {
        let asc = BaseFindDto {
            order: "asc".to_string(),
            ..Default::default()
        };
        assert_eq!(asc.sort_direction(), 1);

        let desc = BaseFindDto::default();
        assert_eq!(desc.sort_direction(), -1);
    }

    #[test]
    fn test_find_dto_deserialize() {
        let json = r#"{
            "search": "test",
            "page": 2,
            "size": 20,
            "workspaceId": "ws-123",
            "filters": [{"field": "status", "value": "active"}]
        }"#;
        let dto: FindDto = serde_json::from_str(json).unwrap();
        assert_eq!(dto.base.search, Some("test".to_string()));
        assert_eq!(dto.base.page, 2);
        assert_eq!(dto.workspace_id, Some("ws-123".to_string()));
        assert_eq!(dto.filters.len(), 1);
    }
}
