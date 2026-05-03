---
name: api-design
description: "API design reference for Rust/Axum: routing conventions, DTO payload patterns, and response envelope. Primary reference: fusion-openapi.json. Load when creating any route handler, DTO struct, or module router."
---

# API Design (Rust / Axum)

> **Primary reference: `fusion-openapi.json`** at the project root.
> All path, payload, and response decisions must follow the patterns in that file.
> Mirrors the Python/FastAPI contract — both backends must expose identical paths.

---

## 1. Module Router Setup

```rust
// src/router/feature.rs
use axum::{Router, routing::{get, post, put, delete}};
use std::sync::Arc;
use crate::state::AppState;

pub fn feature_router() -> Router<Arc<AppState>> {
    Router::new()
        .route("/add",     post(add))
        .route("/update",  put(update))
        .route("/delete",  delete(delete_one))   // id via query param
        .route("/get-all", post(get_all))         // POST — carries FindDto body
        .route("/get-one", get(get_one))          // id via query param
}
```

Register in `main.rs`:

```rust
let app = Router::new()
    .nest("/feature",     feature_router())
    .nest("/ai/api",      ai_api_router())
    .nest("/ai/assistant",ai_assistant_router());
```

Export all module routers from `src/router/mod.rs`.

---

## 2. Standard CRUD Routes

Derived from `fusion-openapi.json`:

| Action | Method | Path | `id` location |
|--------|--------|------|---------------|
| Create | `POST` | `/<module>/add` | Request body |
| Update | `PUT` | `/<module>/update` | Request body field `id` |
| Delete | `DELETE` | `/<module>/delete` | Query param `?id=` |
| List / Filter | `POST` | `/<module>/get-all` | — (body = FindDto) |
| Get single | `GET` | `/<module>/get-one` | Query param `?id=` |

> `get-all` is **POST** — it carries a `FindDto` body.
> `delete` and `get-one` receive `id` via **query param**, not path segment.

---

## 3. Path Naming Rules

| Rule | Correct | Wrong |
|------|---------|-------|
| Segment case | `kebab-case` | `getAll`, `get_all` |
| Standard verbs | `add`, `update`, `delete`, `get-all`, `get-one` | `create`, `remove`, `list`, `fetch` |
| `id` for delete / get-one | `?id=` query param | `/:id` path param |
| `id` for update | Inside request body | `/update/:id` path param |
| Multi-word module | `/<ns>/<module>` via nested `.nest()` | `/<ns>-<module>` |

---

## 4. Extended Action Endpoints

```rust
Router::new()
    .route("/update-status",   put(update_status))
    .route("/multi-update",    put(multi_update))
    .route("/duplicate",       post(duplicate))
    .route("/get-by-pattern",  post(get_by_pattern))
    .route("/upload-file",     post(upload_file))
    .route("/sync-to-qdrant",  post(sync_to_qdrant))
    .route("/check-duplicate", get(check_duplicate))
```

All extra verbs are `kebab-case`. Use `post` for state-mutating actions, `get` for read-only checks.

---

## 5. Path Parameters (Rare Exceptions)

Path params only for non-ID lookups:

```rust
.route("/get-directory/:type",    get(get_directory))  // type slug
.route("/goto/:short_code",       get(redirect))       // permalink
.route("/:username",              get(get_by_username)) // human key
```

**Never use path params for standard CRUD `id`.** Use `?id=` query param.

---

## 6. DTO / Payload Patterns

Derived from 394 schemas in `fusion-openapi.json`.

### 6a. Create DTO

```rust
// src/dto/feature.rs
use serde::{Deserialize, Serialize};
use validator::Validate;

#[derive(Debug, Deserialize, Serialize, Validate)]
#[serde(rename_all = "camelCase")]
pub struct CreateFeatureDto {
    pub name:         Option<String>,
    pub description:  Option<String>,
    pub workspace_id: Option<String>,   // Rust snake_case → JSON camelCase via rename_all
    pub config:       Option<serde_json::Value>,
    pub tags:         Option<Vec<serde_json::Value>>,
    pub created_by:   Option<String>,
    pub updated_by:   Option<String>,
}
```

- All struct fields in **Rust `snake_case`**; serialized as **JSON `camelCase`** via `#[serde(rename_all = "camelCase")]`.
- Most fields are `Option<T>` — matching the nullable pattern in OpenAPI schemas.
- Required fields: annotate with `#[validate(required)]` or use non-optional types.

### 6b. Update DTO

```rust
#[derive(Debug, Deserialize, Serialize, Validate)]
#[serde(rename_all = "camelCase")]
pub struct UpdateFeatureDto {
    pub id:          Option<String>,    // id of the document to update — in body, not path
    pub name:        Option<String>,
    pub description: Option<String>,
    pub workspace_id:Option<String>,
    pub updated_by:  Option<String>,
}
```

- Always includes `id` field — partial update semantics.

### 6c. Find DTO (inherits FindDto base fields)

```rust
#[derive(Debug, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct FindFeatureDto {
    // --- FindDto base fields ---
    pub search:               Option<String>,
    #[serde(rename = "search_by")]
    pub search_by:            Option<Vec<serde_json::Value>>,  // snake_case preserved
    pub operator:             Option<String>,
    pub order_by:             Option<String>,          // JSON: "orderBy"
    pub order:                Option<String>,
    pub page:                 Option<u64>,
    pub size:                 Option<u64>,
    pub search_ignore_special:Option<bool>,            // JSON: "searchIgnoreSpecial"
    pub workspace_id:         Option<String>,          // JSON: "workspaceId"
    pub filters:              Option<Vec<serde_json::Value>>,
    pub organization_id:      Option<String>,          // JSON: "organizationId"
    // --- module-specific filters ---
    pub name:                 Option<String>,
    pub created_by:           Option<String>,          // JSON: "createdBy"
}
```

> `search_by` uses `#[serde(rename = "search_by")]` to preserve its exact snake_case JSON key.
> Default values: `page=1`, `size=10`, `order="desc"`, `order_by="createdAt"`.

---

## 7. Response Envelope

Every handler returns `BaseResponse<T>` or `AppError`.

```rust
// src/util/response.rs
#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
pub struct BaseResponse<T: Serialize> {
    pub success:   bool,
    pub data:      Option<T>,
    pub meta_data: MetaData,      // JSON: "metaData"
}

#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
pub struct MetaData {
    pub execution_time: u64,      // JSON: "executionTime" (milliseconds)
    pub pagination:     Option<PaginationMeta>,
    pub message:        Option<String>,
}

#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
pub struct PaginationMeta {
    pub page:       u64,
    pub size:       u64,
    pub total_page: u64,          // JSON: "totalPage"
    pub total_data: u64,          // JSON: "totalData"
}
```

**Success:**
```json
{ "success": true, "data": {...}, "metaData": { "executionTime": 42 } }
```

**Failure (via AppError → IntoResponse):**
```json
{ "success": false, "data": null, "metaData": { "executionTime": 12, "message": "..." } }
```

- `executionTime` in every response — success or failure.
- `pagination` only on list endpoints.
- Never return a raw struct or status code without this envelope.

---

## 8. Canonical Handler Templates

```rust
use axum::{extract::{Query, State}, Json};
use std::sync::Arc;
use std::time::Instant;

// POST /feature/add
pub async fn add(
    State(state): State<Arc<AppState>>,
    Json(dto): Json<CreateFeatureDto>,
) -> Result<Json<BaseResponse<Feature>>, AppError> {
    let start = Instant::now();
    let data = state.feature_service.add(dto).await?;
    Ok(Json(BaseResponse::success(data, start.elapsed().as_millis() as u64)))
}

// DELETE /feature/delete?id=...
pub async fn delete_one(
    State(state): State<Arc<AppState>>,
    Query(params): Query<IdQuery>,   // struct IdQuery { id: String }
) -> Result<Json<BaseResponse<()>>, AppError> {
    let start = Instant::now();
    state.feature_service.delete(&params.id).await?;
    Ok(Json(BaseResponse::success((), start.elapsed().as_millis() as u64)))
}

// POST /feature/get-all  (POST because it carries a body)
pub async fn get_all(
    State(state): State<Arc<AppState>>,
    Json(dto): Json<FindFeatureDto>,
) -> Result<Json<BaseResponse<Vec<Feature>>>, AppError> {
    let start   = Instant::now();
    let (data, total) = state.feature_service.find(&dto).await?;
    let page    = dto.page.unwrap_or(1);
    let size    = dto.size.unwrap_or(10);
    Ok(Json(BaseResponse::success_paginated(data, total, page, size, start.elapsed().as_millis() as u64)))
}

// GET /feature/get-one?id=...
pub async fn get_one(
    State(state): State<Arc<AppState>>,
    Query(params): Query<IdQuery>,
) -> Result<Json<BaseResponse<Feature>>, AppError> {
    let start = Instant::now();
    let data  = state.feature_service.get(&params.id).await?;
    Ok(Json(BaseResponse::success(data, start.elapsed().as_millis() as u64)))
}
```

---

## 9. Auth

Protected routes use `AuthUser` extractor (implemented via `FromRequestParts`):

```rust
// Protected
pub async fn add(
    _auth: AuthUser,
    State(state): State<Arc<AppState>>,
    Json(dto): Json<CreateFeatureDto>,
) -> Result<Json<BaseResponse<Feature>>, AppError> { ... }

// Public (no AuthUser parameter)
pub async fn login(
    State(state): State<Arc<AppState>>,
    Json(dto): Json<LoginDto>,
) -> Result<Json<BaseResponse<TokenPair>>, AppError> { ... }
```

Security schemes from OpenAPI:
- `JWTBearer` → `AuthUser` extractor
- `JWTRefresh` → `RefreshUser` extractor (refresh-token routes only)

---

## 10. Route Ordering

Declare static routes **before** path-parameter routes:

```rust
Router::new()
    .route("/get-one",     get(get_one))       // static — first
    .route("/get-by-email",get(get_by_email))  // static — first
    .route("/:username",   get(get_by_username)) // path param — last
```

---

## Forbidden Patterns

| Pattern | Reason |
|---------|--------|
| `.route("/delete/:id", delete(...))` | Standard is `?id=` query param |
| `.route("/get-all", get(...))` | Must be `post()` — carries body |
| `.route("/get-one/:id", get(...))` | Use `?id=` query param |
| `.route("/update/:id", put(...))` | `id` belongs in request body |
| `pub struct UpdateDto` without `id` field | Update always carries `id` in body |
| Missing `#[serde(rename_all = "camelCase")]` on DTOs | JSON fields must be camelCase |
| `println!` or `eprintln!` | Use `tracing::info!` / `tracing::error!` |
| `.unwrap()` in handler or service | Use `?` operator; `AppError` propagates |
| Raw JSON `{}` response without envelope | Every response must use `BaseResponse<T>` |
| Missing `executionTime` | Required in every response |
