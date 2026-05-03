---
name: rust-rules-orchestra
description: "Entry point for all Rust/Axum backend rules. AI reads this first to decide which rule file to load."
---

# Rust / Axum — Rules Orchestra

> Read this file first. Load only the specific rule file(s) relevant to your current task.
> Never load all files blindly.

## Directory Index

| File | Scope | Load When |
|------|-------|-----------|
| `api-design/RULE.md` | Routes, path naming, DTO structs, response envelope | **Creating any handler, DTO, or module router** — primary reference: `fusion-openapi.json` |
| _(this file — rules content below)_ | All Rust/Axum architecture, service layer, auth, config | Always read after loading `api-design` |

## Reading Order

1. This file — establishes what is available and when to load it.
2. **Always load `api-design/RULE.md`** for any route or DTO work.
3. Read the rules content below for architecture, service layer, auth, and config.

## When to Update This File

Add a row to the Directory Index table above whenever a new `*/RULE.md` file is added to this folder.

---

## CORE RULES & ARCHITECTURE FLOW

Every Rust/Axum service in this project MUST follow this layered architecture:

```
HTTP Request
  → Router (handler fn)
    → DTO (Serde structs, validated)
      → Service (business logic)
        → Repository (MongoDB / Redis)
          → HTTP Response (BaseResponse envelope)
```

No layer may bypass the one above it. Handlers do not call repositories. Services do not build HTTP responses.

---

## STRICT GUIDELINES

### 1. Response Envelope (Mandatory)

See `api-design/RULE.md` section 7 for the full envelope definition.

Every endpoint MUST return `BaseResponse<T>` — never a raw struct or status code.

`executionTime` (camelCase) is required in every response — success or failure.

---

### 2. Axum Router Design (Thin Handlers)

- **Router files:** `src/router/<module>.rs`, all registered in `src/router/mod.rs`.
- **Handler functions** are thin: extract params → call service → wrap into envelope. Zero business logic.
- Static routes before path params — see `api-design/RULE.md` section 10.
- All route path conventions — see `api-design/RULE.md` section 2–5.

---

### 3. DTO / Request-Response Structs

- **Location:** `src/dto/<module>.rs`
- **Naming:** `Create<Module>Dto`, `Find<Module>Dto`, `Update<Module>Dto`, `<Module>Response`
- **Derive:** `#[derive(Debug, Deserialize, Serialize, Validate)]`
- **JSON field names:** `camelCase` via `#[serde(rename_all = "camelCase")]`
- `search_by` field: use `#[serde(rename = "search_by")]` to preserve the snake_case JSON key
- **Validation:** use `validator` crate; annotate fields with `#[validate(...)]`
- **Boundary enforcement:** validate in the handler via `Valid<Json<T>>` extractor

---

### 4. Service Layer

- **Location:** `src/service/<module>.rs`
- **Struct:** `<Module>Service` accepting `Arc<dyn <Module>Repository>`
- **No direct DB access** in services — all DB calls delegate to the repository trait
- **Dependency injection:** inject via `State<Arc<AppState>>` in handlers
- **Error propagation:** return `Result<T, AppError>` everywhere — no `unwrap()` or `expect()` in service code

---

### 5. Repository / Database Layer

- **Location:** `src/repository/<module>.rs`
- **Pattern:** define a `<Module>Repository` trait in the same file; implement `Mongo<Module>Repository`
- **MongoDB:** `mongodb::Collection<T>` with typed BSON operations
- **Redis:** `redis::AsyncCommands` for cache reads/writes
- **Pagination:** `.skip(offset).limit(size as i64)` returning `(Vec<T>, u64)` tuple

---

### 6. Error Handling

- Central `AppError` enum lives in `src/error.rs`
- `AppError` implements `IntoResponse` — maps every variant to HTTP status + failure envelope
- Required variants: `NotFound`, `Unauthorized`, `Forbidden`, `BadRequest`, `Conflict`, `Validation(Vec<FieldError>)`, `Internal`
- Use `?` operator throughout — bare `.unwrap()` is forbidden outside tests and one-time init
- Log with `tracing::error!` only at the handler boundary

---

### 7. Settings & Configuration

- **Location:** `src/config/mod.rs`
- **Pattern:** `once_cell::sync::Lazy<Config>` or `figment`-based loading from `.env` via `dotenvy`
- **Mandatory env vars:** `MONGO_URI`, `REDIS_URL`, `JWT_SECRET`, `PORT`, `ENABLED_ROUTERS`
- Expose `Config` as `Arc<Config>` inside `AppState`
- Never read `std::env::var` directly outside `config/`

---

### 8. Auth & Security

- **JWT extraction:** Axum extractor `AuthUser` (implemented via `FromRequestParts`)
- **Token sources:** `Authorization: Bearer <token>` header OR `token` cookie
- **Refresh token:** stored in `refresh_token` cookie (HttpOnly, Secure, SameSite=Strict)
- **Protected routes:** use `AuthUser` extractor; public routes explicitly omit it
- Never log tokens, passwords, or connection strings

---

### 9. Pagination

- List endpoints accept `page` and `size` via `FindDto` body (both default to `1` and `10`)
- Response metadata MUST include `totalPage`, `totalData`, `page`, `size`
- Use `calculate_total_pages(total: u64, size: u64) -> u64` from `src/util/pagination.rs`

---

### 10. Async & Performance

- All handlers and service methods MUST be `async fn`
- No `std::thread::sleep` — use `tokio::time::sleep`
- CPU-bound work goes through `tokio::task::spawn_blocking`
- MongoDB and Redis clients are cloned from `Arc<AppState>` — never create new connections per request

---

### 11. Logging & Observability

- Use `tracing` crate: `tracing::info!`, `tracing::warn!`, `tracing::error!`
- Initialize with `tracing_subscriber` in `main.rs`
- Every request must log: method, path, status, duration_ms
- Expose `GET /health` returning `{ "status": "ok", "uptime": <seconds> }`

---

## FILE STRUCTURE & NAMING CONVENTIONS

```
src/
├── main.rs
├── state.rs                 # AppState { mongo, redis, config }
├── error.rs                 # AppError enum + IntoResponse impl
├── config/mod.rs
├── router/
│   ├── mod.rs               # all module routers registered here
│   └── <module>.rs          # handler fns + <module>_router() fn
├── dto/<module>.rs
├── service/<module>.rs
├── repository/<module>.rs
├── model/<module>.rs        # MongoDB document structs
├── middleware/
│   ├── auth.rs              # AuthUser extractor
│   └── request_id.rs
└── util/
    ├── pagination.rs
    └── response.rs          # BaseResponse<T> builder
```

Naming: modules `snake_case`, types/structs `PascalCase`, constants `UPPER_SNAKE_CASE`, JSON fields `camelCase` via Serde.

---

## FORBIDDEN PATTERNS

- ❌ `.unwrap()` or `.expect()` in service or handler code (tests only)
- ❌ Business logic inside handler functions
- ❌ Direct MongoDB/Redis access outside the repository layer
- ❌ Any endpoint missing the `BaseResponse<T>` envelope
- ❌ Blocking calls inside async context without `spawn_blocking`
- ❌ Hardcoded secrets, URIs, or credentials
- ❌ `println!` — use `tracing`
- ❌ `DELETE /delete/:id` path param — standard is `?id=` query param
- ❌ `GET /get-all` method — must be `post()` with body
