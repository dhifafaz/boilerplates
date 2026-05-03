---
name: architecture-layers
description: "Layer boundaries for Python/FastAPI services. Load when adding any new module, router, service, or model to understand where code belongs."
---

# Architecture Layers

Every Python/FastAPI service in this project follows a strict layered architecture. No layer may bypass the one above it.

```
HTTP Request
  → Router (router/<name>.py)        ← thin controller: validate input, call service, wrap response
    → DTO (dto/<name>.py)            ← Pydantic models, input validation
      → Service (service/<name>.py)  ← business logic + data access
        → Models (models/)           ← response wrappers, shared models
          → HTTP Response (BaseResponse envelope)
```

---

## Layer Responsibilities

### `router/`
- FastAPI routers acting as **thin controllers**.
- Define endpoints, validate input DTOs, call services, wrap into `BaseResponse`.
- **No business logic. No direct DB calls.**

### `dto/`
- Pydantic request DTOs and shared find/search DTOs.
- `FeatureDTO`, `UpdateFeatureDTO`, `FindFeatureDTO(FindDTO)`.
- Validate at boundaries here — not inside services.

### `service/`
- All business logic and data access.
- Prefer `service.BaseMongoRepository` and `service.Services` factories.
- Services must not build HTTP responses.

### `models/`
- Response wrappers: `BaseResponse`, `BaseResponseFailed`.
- Shared response models: `Metadata*`, `Pagination`.
- No business logic here.

### `auth/`
- JWT validation and request mutation dependencies.
- `JWTBearer`, `JWTChangeUserId`, `JWTRefresh`.

### `middleware/` & `router/middleware.py`
- Cross-cutting concerns: rate limiting, endpoint disabling, payload decryption.
- Applied globally, not per endpoint.

### `exceptions/`
- Domain exceptions (e.g. `FusionBaseException`) and error categorization.

---

## Forbidden Cross-Layer Shortcuts

| Violation | Correct Fix |
|-----------|-------------|
| DB access directly in a router function | Move to `service/` |
| Business logic inside a router function | Move to `service/` |
| HTTP response construction inside a service | Move to `router/` |
| `dto` types used directly as Mongo documents | Use `model/` structs for DB docs |
