use std::collections::HashMap;

use axum::{
    http::StatusCode,
    response::{IntoResponse, Response},
    Json,
};
use serde::Serialize;
use thiserror::Error;

// ---------------------------------------------------------------------------
// Error classification enums (mirror Python's ErrorCategory / ErrorSubCategory)
// ---------------------------------------------------------------------------

/// Broad error classification for API consumers.
#[derive(Debug, Clone, Copy, Serialize, PartialEq, Eq)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum ErrorCategory {
    ResourceNotFound,
    DataNotFound,
    ConfigurationError,
    ValidationError,
    ParsingError,
    QueryExecutionError,
    ConnectionError,
    TimeoutError,
    PermissionError,
    AuthenticationError,
    UnsupportedOperation,
    InternalError,
}

/// Fine-grained sub-categories.
#[derive(Debug, Clone, Copy, Serialize, PartialEq, Eq)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum ErrorSubCategory {
    // RESOURCE_NOT_FOUND
    ConnectionNotFound,
    QueryNotFound,
    TopicNotFound,
    AccountNotFound,
    DatasourceNotFound,
    WorkspaceNotFound,
    IndexMappingNotFound,

    // VALIDATION_ERROR
    MissingRequiredField,
    InvalidFilterValue,
    InvalidFilterOperator,
    UnsupportedFileFormat,

    // CONFIGURATION_ERROR
    MissingDatabase,
    UnsupportedDatabaseType,
    IndexPatternMismatch,

    // CONNECTION_ERROR
    SqlExecutionFailed,
    EsRequestFailed,

    // TIMEOUT_ERROR
    DatabaseTimeout,
    RequestTimeout,

    // DATA_NOT_FOUND
    EmptyResultSet,

    // PARSING_ERROR
    InvalidQueryFormat,

    // UNSUPPORTED_OPERATION
    UnsupportedChartType,

    // INTERNAL_ERROR
    UnexpectedError,
}

// ---------------------------------------------------------------------------
// BeError – the main application error type
// ---------------------------------------------------------------------------

/// Maps directly to the Python `beBaseException` hierarchy.
/// Each variant corresponds to a concrete Python exception class.
#[derive(Debug, Error)]
pub enum BeError {
    #[error("[RESOURCE_NOT_FOUND] {message}")]
    ResourceNotFound {
        message: String,
        resource_type: String,
        resource_id: Option<String>,
        resource_name: Option<String>,
        sub_category: Option<ErrorSubCategory>,
        meta: HashMap<String, serde_json::Value>,
    },

    #[error("[DATA_NOT_FOUND] {message}")]
    DataNotFound {
        message: String,
        sub_category: Option<ErrorSubCategory>,
        meta: HashMap<String, serde_json::Value>,
    },

    #[error("[CONFIGURATION_ERROR] {message}")]
    Configuration {
        message: String,
        config_key: Option<String>,
        sub_category: Option<ErrorSubCategory>,
        meta: HashMap<String, serde_json::Value>,
    },

    #[error("[VALIDATION_ERROR] {message}")]
    Validation {
        message: String,
        field_name: Option<String>,
        expected_value: Option<String>,
        actual_value: Option<String>,
        sub_category: Option<ErrorSubCategory>,
        meta: HashMap<String, serde_json::Value>,
    },

    #[error("[PARSING_ERROR] {message}")]
    Parsing {
        message: String,
        parse_type: Option<String>,
        sub_category: Option<ErrorSubCategory>,
        meta: HashMap<String, serde_json::Value>,
    },

    #[error("[QUERY_EXECUTION_ERROR] {message}")]
    QueryExecution {
        message: String,
        database_type: Option<String>,
        query: Option<String>,
        sub_category: Option<ErrorSubCategory>,
        meta: HashMap<String, serde_json::Value>,
    },

    #[error("[CONNECTION_ERROR] {message}")]
    Connection {
        message: String,
        service_name: Option<String>,
        host: Option<String>,
        sub_category: Option<ErrorSubCategory>,
        meta: HashMap<String, serde_json::Value>,
    },

    #[error("[TIMEOUT_ERROR] {message}")]
    Timeout {
        message: String,
        operation: Option<String>,
        timeout_seconds: Option<u64>,
        sub_category: Option<ErrorSubCategory>,
        meta: HashMap<String, serde_json::Value>,
    },

    #[error("[UNSUPPORTED_OPERATION] {message}")]
    UnsupportedOperation {
        message: String,
        operation: Option<String>,
        context: Option<String>,
        sub_category: Option<ErrorSubCategory>,
        meta: HashMap<String, serde_json::Value>,
    },

    #[error("[INTERNAL_ERROR] {message}")]
    Internal {
        message: String,
        #[source]
        source: Option<Box<dyn std::error::Error + Send + Sync>>,
        sub_category: Option<ErrorSubCategory>,
        meta: HashMap<String, serde_json::Value>,
    },

    #[error("[AUTHENTICATION_ERROR] {message}")]
    Authentication {
        message: String,
        meta: HashMap<String, serde_json::Value>,
    },

    #[error("[PERMISSION_ERROR] {message}")]
    Permission {
        message: String,
        meta: HashMap<String, serde_json::Value>,
    },
}

// ---------------------------------------------------------------------------
// Convenience constructors
// ---------------------------------------------------------------------------

impl BeError {
    pub fn resource_not_found(resource_type: &str, resource_id: &str) -> Self {
        Self::ResourceNotFound {
            message: format!("{resource_type} not found: '{resource_id}'"),
            resource_type: resource_type.to_string(),
            resource_id: Some(resource_id.to_string()),
            resource_name: None,
            sub_category: None,
            meta: HashMap::new(),
        }
    }

    pub fn data_not_found(message: impl Into<String>) -> Self {
        Self::DataNotFound {
            message: message.into(),
            sub_category: Some(ErrorSubCategory::EmptyResultSet),
            meta: HashMap::new(),
        }
    }

    pub fn validation(message: impl Into<String>) -> Self {
        Self::Validation {
            message: message.into(),
            field_name: None,
            expected_value: None,
            actual_value: None,
            sub_category: None,
            meta: HashMap::new(),
        }
    }

    pub fn validation_field(field: &str, message: impl Into<String>) -> Self {
        Self::Validation {
            message: message.into(),
            field_name: Some(field.to_string()),
            expected_value: None,
            actual_value: None,
            sub_category: Some(ErrorSubCategory::MissingRequiredField),
            meta: HashMap::new(),
        }
    }

    pub fn configuration(message: impl Into<String>) -> Self {
        Self::Configuration {
            message: message.into(),
            config_key: None,
            sub_category: None,
            meta: HashMap::new(),
        }
    }

    pub fn authentication(message: impl Into<String>) -> Self {
        Self::Authentication {
            message: message.into(),
            meta: HashMap::new(),
        }
    }

    pub fn permission(message: impl Into<String>) -> Self {
        Self::Permission {
            message: message.into(),
            meta: HashMap::new(),
        }
    }

    pub fn internal(source: impl std::error::Error + Send + Sync + 'static) -> Self {
        Self::Internal {
            message: source.to_string(),
            source: Some(Box::new(source)),
            sub_category: Some(ErrorSubCategory::UnexpectedError),
            meta: HashMap::new(),
        }
    }

    pub fn internal_msg(message: impl Into<String>) -> Self {
        Self::Internal {
            message: message.into(),
            source: None,
            sub_category: Some(ErrorSubCategory::UnexpectedError),
            meta: HashMap::new(),
        }
    }

    /// Attach extra key-value metadata (builder pattern).
    pub fn with_meta(mut self, key: impl Into<String>, value: serde_json::Value) -> Self {
        match &mut self {
            Self::ResourceNotFound { meta, .. }
            | Self::DataNotFound { meta, .. }
            | Self::Configuration { meta, .. }
            | Self::Validation { meta, .. }
            | Self::Parsing { meta, .. }
            | Self::QueryExecution { meta, .. }
            | Self::Connection { meta, .. }
            | Self::Timeout { meta, .. }
            | Self::UnsupportedOperation { meta, .. }
            | Self::Internal { meta, .. }
            | Self::Authentication { meta, .. }
            | Self::Permission { meta, .. } => {
                meta.insert(key.into(), value);
            }
        }
        self
    }
}

// ---------------------------------------------------------------------------
// BeError → HTTP response (mirrors Python's BaseResponseFailed)
// ---------------------------------------------------------------------------

#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
struct ErrorResponseBody {
    meta_data: ErrorMetadata,
    data: Option<serde_json::Value>,
    copyright: &'static str,
}

#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
struct ErrorMetadata {
    status: bool,
    message: String,
    error_category: ErrorCategory,
    #[serde(skip_serializing_if = "Option::is_none")]
    error_sub_category: Option<ErrorSubCategory>,
    #[serde(flatten)]
    extra: HashMap<String, serde_json::Value>,
}

const COPYRIGHT: &str = "Copyright (c) 2023 eBdesk Teknologi. All Rights Reserved.";

impl IntoResponse for BeError {
    fn into_response(self) -> Response {
        let (status, category, sub_category, message, meta) = match &self {
            BeError::ResourceNotFound {
                message,
                sub_category,
                meta,
                ..
            } => (
                StatusCode::NOT_FOUND,
                ErrorCategory::ResourceNotFound,
                *sub_category,
                message.clone(),
                meta.clone(),
            ),
            BeError::DataNotFound {
                message,
                sub_category,
                meta,
            } => (
                StatusCode::NOT_FOUND,
                ErrorCategory::DataNotFound,
                *sub_category,
                message.clone(),
                meta.clone(),
            ),
            BeError::Validation {
                message,
                sub_category,
                meta,
                ..
            } => (
                StatusCode::BAD_REQUEST,
                ErrorCategory::ValidationError,
                *sub_category,
                message.clone(),
                meta.clone(),
            ),
            BeError::Authentication { message, meta } => (
                StatusCode::UNAUTHORIZED,
                ErrorCategory::AuthenticationError,
                None,
                message.clone(),
                meta.clone(),
            ),
            BeError::Permission { message, meta } => (
                StatusCode::FORBIDDEN,
                ErrorCategory::PermissionError,
                None,
                message.clone(),
                meta.clone(),
            ),
            BeError::Configuration {
                message,
                sub_category,
                meta,
                ..
            } => (
                StatusCode::INTERNAL_SERVER_ERROR,
                ErrorCategory::ConfigurationError,
                *sub_category,
                message.clone(),
                meta.clone(),
            ),
            BeError::Parsing {
                message,
                sub_category,
                meta,
                ..
            } => (
                StatusCode::BAD_REQUEST,
                ErrorCategory::ParsingError,
                *sub_category,
                message.clone(),
                meta.clone(),
            ),
            BeError::QueryExecution {
                message,
                sub_category,
                meta,
                ..
            } => (
                StatusCode::INTERNAL_SERVER_ERROR,
                ErrorCategory::QueryExecutionError,
                *sub_category,
                message.clone(),
                meta.clone(),
            ),
            BeError::Connection {
                message,
                sub_category,
                meta,
                ..
            } => (
                StatusCode::BAD_GATEWAY,
                ErrorCategory::ConnectionError,
                *sub_category,
                message.clone(),
                meta.clone(),
            ),
            BeError::Timeout {
                message,
                sub_category,
                meta,
                ..
            } => (
                StatusCode::GATEWAY_TIMEOUT,
                ErrorCategory::TimeoutError,
                *sub_category,
                message.clone(),
                meta.clone(),
            ),
            BeError::UnsupportedOperation {
                message,
                sub_category,
                meta,
                ..
            } => (
                StatusCode::BAD_REQUEST,
                ErrorCategory::UnsupportedOperation,
                *sub_category,
                message.clone(),
                meta.clone(),
            ),
            BeError::Internal {
                message,
                sub_category,
                meta,
                ..
            } => (
                StatusCode::INTERNAL_SERVER_ERROR,
                ErrorCategory::InternalError,
                *sub_category,
                message.clone(),
                meta.clone(),
            ),
        };

        let body = ErrorResponseBody {
            meta_data: ErrorMetadata {
                status: false,
                message,
                error_category: category,
                error_sub_category: sub_category,
                extra: meta,
            },
            data: None,
            copyright: COPYRIGHT,
        };

        (status, Json(body)).into_response()
    }
}

// ---------------------------------------------------------------------------
// Result alias
// ---------------------------------------------------------------------------

pub type BeResult<T> = Result<T, BeError>;
