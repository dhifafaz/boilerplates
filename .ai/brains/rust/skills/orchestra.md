---
name: rust-skills-orchestra
description: "Entry point for all Rust/Axum backend skills. Self-contained — no separate skill.md yet. AI reads this file directly for concrete Axum templates and step-by-step module patterns."
---

# Rust / Axum — Skills

> This file is both the orchestra index AND the skills content.
> When a separate `skill.md` is added to this directory, update the index table below.
> Always apply rules from `.ai-brains/rust/rules/orchestra.md` alongside these templates.

## Directory Index

| File | Scope | Load When |
|------|-------|-----------|
| _(this file)_ | All Rust/Axum module development | Load when building or extending any Rust backend module |

## Decision Guide

| Task | Go To |
|------|-------|
| New CRUD module end-to-end | Checklist at the bottom + Templates 4–7 |
| AppState wiring | Template 1 |
| Response envelope | Template 2 |
| Error mapping | Template 3 |
| DTO definition | Template 4 |
| Repository trait + Mongo impl | Template 5 |
| Service with DI | Template 6 |
| Handler + router setup | Template 7 |
| Register router in main | Template 8 |

---

## Template Map (What Lives Where)

| File | Purpose |
|------|---------|
| `src/main.rs` | App bootstrap: Axum router, middleware, port bind |
| `src/state.rs` | `AppState` — MongoDB client, Redis client, Config |
| `src/config/mod.rs` | Settings struct, env loading via `dotenvy` |
| `src/error.rs` | Central `AppError` enum → HTTP response mapping |
| `src/util/response.rs` | `BaseResponse<T>` envelope builder |
| `src/util/pagination.rs` | `calculate_total_pages`, `PaginationMeta` |
| `src/middleware/auth.rs` | `AuthUser` extractor (JWT validation) |
| `src/router/<module>.rs` | Handler fns + `<module>_router()` builder |
| `src/dto/<module>.rs` | Serde request/response structs per module |
| `src/service/<module>.rs` | Business logic per module |
| `src/repository/<module>.rs` | Repository trait + MongoDB implementation |
| `src/model/<module>.rs` | MongoDB document structs (BSON-compatible) |

---

## Template 1 — AppState

```rust
// src/state.rs
use std::sync::Arc;
use mongodb::Client as MongoClient;
use redis::Client as RedisClient;
use crate::config::Config;

#[derive(Clone)]
pub struct AppState {
    pub mongo: Arc<MongoClient>,
    pub redis: Arc<RedisClient>,
    pub config: Arc<Config>,
    // add service fields here:
    // pub user_service: Arc<UserService>,
}

impl AppState {
    pub async fn init() -> Self {
        let config = Arc::new(Config::from_env());
        let mongo = Arc::new(
            MongoClient::with_uri_str(&config.mongo_uri).await.expect("MongoDB connect failed"),
        );
        let redis = Arc::new(
            RedisClient::open(config.redis_url.as_str()).expect("Redis connect failed"),
        );
        Self { mongo, redis, config }
    }
}
```

---

## Template 2 — BaseResponse Envelope

```rust
// src/util/response.rs
use axum::{response::IntoResponse, Json};
use serde::Serialize;

#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
pub struct BaseResponse<T: Serialize> {
    pub success: bool,
    pub message: String,
    pub data: Option<T>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub metadata: Option<ResponseMetadata>,
}

#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
pub struct ResponseMetadata {
    pub execution_time: u64,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub pagination: Option<PaginationMeta>,
}

#[derive(Serialize, Clone)]
#[serde(rename_all = "camelCase")]
pub struct PaginationMeta {
    pub page: u64,
    pub size: u64,
    pub total_page: u64,
    pub total_data: u64,
}

impl<T: Serialize> BaseResponse<T> {
    pub fn ok(message: &str, data: T, execution_time: u64) -> impl IntoResponse {
        Json(Self {
            success: true,
            message: message.to_string(),
            data: Some(data),
            metadata: Some(ResponseMetadata { execution_time, pagination: None }),
        })
    }

    pub fn paginated(
        message: &str,
        data: T,
        meta: PaginationMeta,
        execution_time: u64,
    ) -> impl IntoResponse {
        Json(Self {
            success: true,
            message: message.to_string(),
            data: Some(data),
            metadata: Some(ResponseMetadata {
                execution_time,
                pagination: Some(meta),
            }),
        })
    }
}

// src/util/pagination.rs
pub fn calculate_total_pages(total: u64, size: u64) -> u64 {
    if size == 0 { return 0; }
    (total + size - 1) / size
}
```

---

## Template 3 — AppError

```rust
// src/error.rs
use axum::{
    http::StatusCode,
    response::{IntoResponse, Response},
    Json,
};
use serde::Serialize;

#[derive(Debug)]
pub enum AppError {
    NotFound(String),
    Unauthorized(String),
    Forbidden(String),
    BadRequest(String),
    Conflict(String),
    Validation(Vec<FieldError>),
    Internal(String),
}

#[derive(Serialize)]
pub struct FieldError {
    pub field: String,
    pub message: String,
}

#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
struct ErrorEnvelope {
    success: bool,
    message: String,
    error_code: String,
    data: Option<serde_json::Value>,
}

impl IntoResponse for AppError {
    fn into_response(self) -> Response {
        let (status, message, error_code, data) = match self {
            AppError::NotFound(m)     => (StatusCode::NOT_FOUND, m, "NOT_FOUND", None),
            AppError::Unauthorized(m) => (StatusCode::UNAUTHORIZED, m, "UNAUTHORIZED", None),
            AppError::Forbidden(m)    => (StatusCode::FORBIDDEN, m, "FORBIDDEN", None),
            AppError::BadRequest(m)   => (StatusCode::BAD_REQUEST, m, "BAD_REQUEST", None),
            AppError::Conflict(m)     => (StatusCode::CONFLICT, m, "CONFLICT", None),
            AppError::Validation(e)   => (
                StatusCode::UNPROCESSABLE_ENTITY,
                "Validation failed".to_string(),
                "VALIDATION_ERROR",
                Some(serde_json::to_value(e).unwrap_or_default()),
            ),
            AppError::Internal(m) => {
                tracing::error!("Internal error: {}", m);
                (
                    StatusCode::INTERNAL_SERVER_ERROR,
                    "Internal server error".to_string(),
                    "INTERNAL_ERROR",
                    None,
                )
            }
        };
        (
            status,
            Json(ErrorEnvelope {
                success: false,
                message,
                error_code: error_code.to_string(),
                data,
            }),
        )
            .into_response()
    }
}
```

---

## Template 4 — DTO

```rust
// src/dto/user.rs
use serde::{Deserialize, Serialize};
use validator::Validate;

#[derive(Debug, Deserialize, Validate)]
#[serde(rename_all = "camelCase")]
pub struct CreateUserDto {
    #[validate(length(min = 2, max = 50))]
    pub full_name: String,
    #[validate(email)]
    pub email: String,
    #[validate(length(min = 8))]
    pub password: String,
}

#[derive(Debug, Deserialize, Clone)]
#[serde(rename_all = "camelCase")]
pub struct FindUserDto {
    #[serde(default = "default_page")]
    pub page: u64,
    #[serde(default = "default_size")]
    pub size: u64,
    pub search: Option<String>,
    pub order_by: Option<String>,
}

fn default_page() -> u64 { 1 }
fn default_size() -> u64 { 10 }

#[derive(Debug, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct UserResponse {
    pub id: String,
    pub full_name: String,
    pub email: String,
    pub created_at: String,
}
```

---

## Template 5 — Repository Trait + MongoDB Implementation

```rust
// src/repository/user.rs
use async_trait::async_trait;
use mongodb::{
    bson::{doc, oid::ObjectId, DateTime},
    Collection,
};
use crate::{
    dto::user::{CreateUserDto, FindUserDto},
    error::AppError,
    model::user::User,
};

#[async_trait]
pub trait UserRepository: Send + Sync {
    async fn create(&self, dto: CreateUserDto) -> Result<User, AppError>;
    async fn find_all(&self, dto: FindUserDto) -> Result<(Vec<User>, u64), AppError>;
    async fn find_by_id(&self, id: &str) -> Result<User, AppError>;
    async fn update(&self, id: &str, patch: serde_json::Value) -> Result<User, AppError>;
    async fn delete(&self, id: &str) -> Result<(), AppError>;
}

pub struct MongoUserRepository {
    collection: Collection<User>,
}

impl MongoUserRepository {
    pub fn new(collection: Collection<User>) -> Self {
        Self { collection }
    }
}

#[async_trait]
impl UserRepository for MongoUserRepository {
    async fn find_all(&self, dto: FindUserDto) -> Result<(Vec<User>, u64), AppError> {
        let filter = doc! {};
        let offset = (dto.page - 1) * dto.size;
        let find_options = mongodb::options::FindOptions::builder()
            .skip(offset)
            .limit(dto.size as i64)
            .build();

        let total = self.collection
            .count_documents(filter.clone(), None)
            .await
            .map_err(|e| AppError::Internal(e.to_string()))?;

        let cursor = self.collection
            .find(filter, find_options)
            .await
            .map_err(|e| AppError::Internal(e.to_string()))?;

        let data = cursor
            .try_collect::<Vec<User>>()
            .await
            .map_err(|e| AppError::Internal(e.to_string()))?;

        Ok((data, total))
    }

    async fn find_by_id(&self, id: &str) -> Result<User, AppError> {
        let oid = ObjectId::parse_str(id)
            .map_err(|_| AppError::BadRequest("Invalid ID format".into()))?;

        self.collection
            .find_one(doc! { "_id": oid }, None)
            .await
            .map_err(|e| AppError::Internal(e.to_string()))?
            .ok_or_else(|| AppError::NotFound("User not found".into()))
    }

    // implement create, update, delete similarly
    async fn create(&self, _dto: CreateUserDto) -> Result<User, AppError> { todo!() }
    async fn update(&self, _id: &str, _patch: serde_json::Value) -> Result<User, AppError> { todo!() }
    async fn delete(&self, _id: &str) -> Result<(), AppError> { todo!() }
}
```

---

## Template 6 — Service

```rust
// src/service/user.rs
use std::sync::Arc;
use crate::{
    dto::user::{CreateUserDto, FindUserDto, UserResponse},
    error::AppError,
    repository::user::UserRepository,
};

pub struct UserService {
    repo: Arc<dyn UserRepository>,
}

impl UserService {
    pub fn new(repo: Arc<dyn UserRepository>) -> Self {
        Self { repo }
    }

    pub async fn create_user(&self, dto: CreateUserDto) -> Result<UserResponse, AppError> {
        // Add domain rules here (e.g., check duplicate email) before persisting
        let user = self.repo.create(dto).await?;
        Ok(user.into())
    }

    pub async fn get_all(
        &self,
        dto: FindUserDto,
    ) -> Result<(Vec<UserResponse>, u64), AppError> {
        let (users, total) = self.repo.find_all(dto).await?;
        Ok((users.into_iter().map(|u| u.into()).collect(), total))
    }

    pub async fn get_by_id(&self, id: &str) -> Result<UserResponse, AppError> {
        let user = self.repo.find_by_id(id).await?;
        Ok(user.into())
    }
}
```

---

## Template 7 — Router / Handler

```rust
// src/router/user.rs
use axum::{
    extract::{Path, Query, State},
    routing::{delete, get, post, put},
    Json, Router,
};
use std::{sync::Arc, time::Instant};
use crate::{
    dto::user::{CreateUserDto, FindUserDto},
    error::AppError,
    middleware::auth::AuthUser,
    state::AppState,
    util::{
        pagination::{calculate_total_pages, PaginationMeta},
        response::BaseResponse,
    },
};

pub fn user_router() -> Router<Arc<AppState>> {
    Router::new()
        .route("/user/add",          post(create_user))
        .route("/user/get-all",      get(get_all_users))
        .route("/user/get/:id",      get(get_user_by_id))
        .route("/user/update/:id",   put(update_user))
        .route("/user/remove/:id",   delete(delete_user))
}

async fn create_user(
    _auth: AuthUser,
    State(state): State<Arc<AppState>>,
    Json(dto): Json<CreateUserDto>,
) -> Result<impl axum::response::IntoResponse, AppError> {
    let start = Instant::now();
    let data = state.user_service.create_user(dto).await?;
    Ok(BaseResponse::ok("User created", data, start.elapsed().as_millis() as u64))
}

async fn get_all_users(
    _auth: AuthUser,
    State(state): State<Arc<AppState>>,
    Query(dto): Query<FindUserDto>,
) -> Result<impl axum::response::IntoResponse, AppError> {
    let start = Instant::now();
    let (data, total) = state.user_service.get_all(dto.clone()).await?;
    let meta = PaginationMeta {
        page: dto.page,
        size: dto.size,
        total_page: calculate_total_pages(total, dto.size),
        total_data: total,
    };
    Ok(BaseResponse::paginated("Users retrieved", data, meta, start.elapsed().as_millis() as u64))
}

async fn get_user_by_id(
    _auth: AuthUser,
    State(state): State<Arc<AppState>>,
    Path(id): Path<String>,
) -> Result<impl axum::response::IntoResponse, AppError> {
    let start = Instant::now();
    let data = state.user_service.get_by_id(&id).await?;
    Ok(BaseResponse::ok("User retrieved", data, start.elapsed().as_millis() as u64))
}

// implement update_user and delete_user following the same pattern
async fn update_user() -> &'static str { todo!() }
async fn delete_user() -> &'static str { todo!() }
```

---

## Template 8 — main.rs (App Bootstrap + Router Registration)

```rust
// src/main.rs
use axum::{routing::get, Json, Router};
use std::sync::Arc;
use tower_http::{cors::CorsLayer, trace::TraceLayer};

#[tokio::main]
async fn main() {
    tracing_subscriber::fmt()
        .with_env_filter(std::env::var("RUST_LOG").unwrap_or_else(|_| "info".into()))
        .init();

    let state = Arc::new(AppState::init().await);
    let port = state.config.port;

    let app = Router::new()
        .nest("/api/v1", api_router())
        .route("/health", get(|| async { Json(serde_json::json!({ "status": "ok" })) }))
        .layer(CorsLayer::permissive())
        .layer(TraceLayer::new_for_http())
        .with_state(state);

    let addr = std::net::SocketAddr::from(([0, 0, 0, 0], port));
    tracing::info!("Listening on {}", addr);
    axum::Server::bind(&addr)
        .serve(app.into_make_service())
        .await
        .unwrap();
}

fn api_router() -> Router<Arc<AppState>> {
    Router::new()
        .merge(crate::router::user::user_router())
        // .merge(crate::router::product::product_router())
        // add more module routers here
}
```

---

## Checklist: Add a New Module

```
1. src/dto/<module>.rs          — DTOs: Create/Find/Update + Response structs
2. src/model/<module>.rs        — MongoDB document struct (Deserialize, Serialize)
3. src/repository/<module>.rs   — Repository trait + MongoRepository impl
4. src/service/<module>.rs      — Business logic using Arc<dyn Repository>
5. src/router/<module>.rs       — Handler fns + <module>_router() fn
6. src/state.rs                 — Add <Module>Service field to AppState, init in AppState::init()
7. src/main.rs                  — .merge(crate::router::<module>::<module>_router()) in api_router()
```

Verify after each step:
- [ ] All handlers return `Result<impl IntoResponse, AppError>`
- [ ] All responses use `BaseResponse::ok` or `BaseResponse::paginated`
- [ ] List endpoints include `PaginationMeta`
- [ ] `AuthUser` extractor present on protected routes
- [ ] No `.unwrap()` outside of init / tests
- [ ] `tracing::error!` used for unexpected errors, not `println!`

---

## When to Update This File

When a separate `skill.md` (or topic-specific skill files) is added to this directory:
1. Add a row to the Directory Index table at the top.
2. Move the relevant skill sections to the new file.
3. Keep this file as the index + decision guide only.
