use axum::{
    http::StatusCode,
    response::{IntoResponse, Response},
    Json,
};
use serde::Serialize;
use std::time::Duration;

use crate::pagination::Pagination;

// ---------------------------------------------------------------------------
// Success metadata (mirrors Python's MetadataSuccess)
// ---------------------------------------------------------------------------

#[derive(Debug, Clone, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct MetadataSuccess {
    pub pagination: Pagination,
    pub status: bool,
    pub execution_time: u64,
    pub response_code: u16,
    pub message: String,
}

impl Default for MetadataSuccess {
    fn default() -> Self {
        Self {
            pagination: Pagination::default(),
            status: true,
            execution_time: 0,
            response_code: 200,
            message: "Success".to_string(),
        }
    }
}

// ---------------------------------------------------------------------------
// Failed metadata (mirrors Python's MetadataFailed)
// ---------------------------------------------------------------------------

#[derive(Debug, Clone, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct MetadataFailed {
    pub pagination: Pagination,
    pub status: bool,
    pub execution_time: u64,
    pub response_code: u16,
    pub message: String,
}

impl Default for MetadataFailed {
    fn default() -> Self {
        Self {
            pagination: Pagination::default(),
            status: false,
            execution_time: 0,
            response_code: 400,
            message: "Failed".to_string(),
        }
    }
}

// ---------------------------------------------------------------------------
// BaseResponse (success envelope)
// ---------------------------------------------------------------------------

const COPYRIGHT: &str = "Copyright (c) 2023 eBdesk Teknologi. All Rights Reserved.";

#[derive(Debug, Clone, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct BaseResponse<T: Serialize> {
    pub meta_data: MetadataSuccess,
    pub data: T,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub additional_info: Option<serde_json::Value>,
    pub copyright: String,
}

impl<T: Serialize> BaseResponse<T> {
    /// Build a success response with data and execution duration.
    pub fn new(data: T, elapsed: Duration) -> Self {
        Self {
            meta_data: MetadataSuccess {
                execution_time: elapsed.as_millis() as u64,
                ..Default::default()
            },
            data,
            additional_info: None,
            copyright: COPYRIGHT.to_string(),
        }
    }

    /// Build a paginated success response.
    pub fn paginated(data: T, pagination: Pagination, elapsed: Duration) -> Self {
        Self {
            meta_data: MetadataSuccess {
                pagination,
                execution_time: elapsed.as_millis() as u64,
                ..Default::default()
            },
            data,
            additional_info: None,
            copyright: COPYRIGHT.to_string(),
        }
    }

    /// Attach optional additional info.
    pub fn with_additional_info(mut self, info: serde_json::Value) -> Self {
        self.additional_info = Some(info);
        self
    }
}

impl<T: Serialize> IntoResponse for BaseResponse<T> {
    fn into_response(self) -> Response {
        (StatusCode::OK, Json(self)).into_response()
    }
}

// ---------------------------------------------------------------------------
// BaseResponseFailed (error envelope — used by exception handler)
// ---------------------------------------------------------------------------

#[derive(Debug, Clone, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct BaseResponseFailed {
    pub meta_data: MetadataFailed,
    pub data: Option<serde_json::Value>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub additional_info: Option<serde_json::Value>,
    pub copyright: String,
}

impl BaseResponseFailed {
    pub fn new(message: impl Into<String>, elapsed: Duration) -> Self {
        Self {
            meta_data: MetadataFailed {
                execution_time: elapsed.as_millis() as u64,
                message: message.into(),
                ..Default::default()
            },
            data: None,
            additional_info: None,
            copyright: COPYRIGHT.to_string(),
        }
    }
}

impl IntoResponse for BaseResponseFailed {
    fn into_response(self) -> Response {
        (
            StatusCode::BAD_REQUEST,
            Json(self),
        )
            .into_response()
    }
}
