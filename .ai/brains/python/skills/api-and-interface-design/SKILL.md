---
name: api-and-interface-design
description: "FastAPI backend template (be-python) API conventions: routers/DTOs/services layout, BaseResponse envelope, JWT (bearer+cookies), pagination, errors, env/settings loading, and optional encrypted payloads (ENC_ACTIVE). Use when adding or changing endpoints or module boundaries in the be-python backend."
---

# FastAPI Backend API & Interface Design (be-python template)

## Overview

This repository includes a concrete FastAPI backend template under `.builder/template/be-python`. It has established conventions for:

- How routers are structured and registered
- How request DTOs are modeled/validated
- How responses are wrapped (success + failure)
- How JWT auth/session context is applied
- How pagination and filtering works (Mongo-style)
- Optional request/response encryption at the HTTP boundary

The goal is to keep the backend’s public contract stable and predictable for clients.

## When to use this skill

Use this when you are:

- Adding a new FastAPI router/module
- Adding/changing endpoints in an existing router
- Designing DTOs (request bodies) and service interfaces
- Standardizing response shapes, errors, pagination, or auth behavior
- Working with env/config knobs (router enablement, JWT, encryption)

## Template map (what lives where)

- `api.py`
  - FastAPI app entrypoint
  - Parses CLI args at import time
  - Loads `Setting(...)` and includes routers dynamically
  - Adds middleware (CORS, sessions, decrypt payload)
  - Runs uvicorn programmatically
- `config/base.py`
  - `BaseSetting` via `pydantic.v1.BaseSettings`
  - `Setting` singleton that loads `.env` + CLI overrides
  - Builds `ACTIVE_ROUTERS` for OpenAPI schema inclusion
- `router/`
  - FastAPI routers (one file per module)
  - Conventional endpoints: `add`, `update`, `delete`, `get-all`, `get-one`, etc.
- `dto/`
  - Pydantic DTOs for request bodies and common “find/list” parameters
  - Note: the template intentionally uses camelCase field names to match JSON
- `service/`
  - Business logic, Mongo/Redis access
  - Uses `BaseMongoRepository` + `Services` factory
- `models/`
  - Response envelope models: `BaseResponse`, `BaseResponseFailed`
  - Metadata: `MetadataSuccess`, `MetadataFailed`
  - Pagination: `Pagination`
- `auth/`
  - JWT signing/decoding (`auth_handler.py`)
  - FastAPI auth dependencies (`auth_bearer.py`)
- `middleware/` and `router/middleware.py`
  - Middlewares (rate limiting, optional payload decryption)
- `util/`
  - Mongo query builder, crypto helpers, redis/mongo clients, misc utilities

## Runtime & configuration conventions

### Run the server

Run using `python api.py ...` (not `uvicorn api:app ...`). The template’s `api.py` parses CLI args during import, which commonly breaks when using the `uvicorn` CLI.

Common:

```bash
python api.py --port {8020}
```

### Router enablement (docs + runtime)

There are two knobs:

1) `--routers` CLI arg (comma-separated)
- Enables a subset of routers.
- Supports endpoint filtering using bracket syntax, e.g. `user[add:get-all]`.

2) `ENABLED_ROUTERS` env (comma-separated)
- Allowlist of routers to include.
- If empty, all routers in `ROUTER_MODULES` are enabled.

Example:

```bash
python api.py --routers auth[login:refresh],user[get-all:get-one] --port {8020}
```

## Router + endpoint design (the public contract)

### Router construction pattern

Routers follow a consistent pattern:

- `tag` is derived from the filename
- `APIRouter` is created via `router_param_builder(tag)`
- `include_in_schema` is controlled via `is_include_schema(tag, endpoint_name)`

Key behavior in `router_param_builder(tag, jwt=True)`:

- `prefix` becomes `/{tag.replace('_', '/').replace('-', '_')}`
  - Use underscores in filenames to create nested path segments.
  - Example: `router/app_users.py` → prefix `/app/users`.
- `dependencies` default to JWT protection (`Depends(JWTBearer())`) when `settings.JWT_ACTIVE` is true.
  - For public routers (e.g. auth), pass `jwt=False`.

### Endpoint path style (RPC-style)

This template is intentionally not pure REST resource routing. Existing modules use verb-ish action paths:

- `POST /<module>/add`
- `PUT /<module>/update`
- `DELETE /<module>/delete`
- `POST /<module>/get-all` (filter + pagination in request body)
- `GET /<module>/get-one?id=...`

When extending the API, prefer following the existing style so clients stay consistent.

## DTO conventions (inputs)

- DTOs live in `dto/` and use `pydantic.BaseModel`.
- Keep field names in **camelCase** when the JSON contract is camelCase (this template does that broadly: `workspaceId`, `orderBy`, `totalElements`, etc.).
- For list/find endpoints, reuse/extend:
  - `dto.BaseFindDTO`, `dto.FindDTO` (supports `page`, `size`, `orderBy`, `order`, `search`, `filters`, `organizationId`, etc.).
- Put boundary validation in DTO validators when possible.
  - Example: `dto/auth.py` validates email format, MX record existence, and (optionally) deliverability via external API with Redis caching.

Rule of thumb:

- Validate at boundaries (DTO/router).
- Services can assume DTOs are already well-formed.

## Response envelope conventions (outputs)

### Success

Return `models.base_response.BaseResponse`.

- Always include execution time in metadata.
- For lists, include pagination.

Pattern:

```python
start_time = time()
# ...
return BaseResponse(
    data=data,
    metaData=MetadataSuccess(executionTime=get_execution_time(start_time)),
)
```

Pagination pattern:

```python
data, count = obj.get_all(dto)
return BaseResponse(
    data=data,
    metaData=MetadataSuccess(
        pagination=Pagination.count_total_pages(dto.size, count),
        executionTime=get_execution_time(start_time),
    ),
)
```

### Failure

Routers typically raise `fastapi.HTTPException` where `detail` is a serialized `BaseResponseFailed`:

```python
except Exception as error:
    raise HTTPException(
        status_code=400,
        detail=BaseResponseFailed(
            metaData=MetadataFailed(
                executionTime=get_execution_time(start_time),
                message=str(error),
            )
        ).dict(),
    )
```

Guidance:

- Use specific status codes when possible (401 missing/expired auth, 403 invalid session/forbidden).
- Keep messages user-safe: don’t leak secrets (JWTs, passwords, DB URIs, internal stack traces).
- `MetadataSuccess`/`MetadataFailed` allow extra fields (`extra = "allow"`), so it’s safe to attach structured details when needed.

## Auth & session conventions

### Token sources

Auth dependencies support both:

- `Authorization: Bearer <token>`
- Cookies (`token` and `refresh_token`) set by the auth router

### Multi-login vs single-login

JWT payload includes `multiLogin`.

- If `multiLogin` is `false`, the backend stores the active access token in Redis under `session:{user_id}`.
- `JWTBearer` enforces that the presented token matches that Redis value.

### Dependencies for injecting user context

The template includes helper dependencies that mutate request body/query context:

- `JWTChangeUserId`, `JWTChangeCreatedBy`: inject `id`, `userId`, `createdBy`, `permissionId` into the request so clients can’t spoof ownership.
- `JWTFilterUserIdBody`, `JWTFilterOrganizationIdBody`: append filters to the incoming `filters` list and stash a modified DTO into `request.state.find_dto`.

Prefer these dependencies for “current user” or “scoped list” endpoints instead of trusting client-provided IDs.

## Services + database conventions

- Domain logic lives in `service/<module>.py` and typically defines a class extending `service.BaseMongoRepository`.
- Get Mongo collections via `self.get_collection(settings.MONGO_COLLECTION_...)`.
  - Collection and DB names are env-driven; don’t hardcode.
  - `BaseMongoRepository` can route certain collections to a “main” Mongo client when enabled.
- For list endpoints:
  - Use `util.helper.mongo_query_builder(dto, ...)` to translate `FindDTO`-style inputs into Mongo filters.
  - Implement pagination using `.skip((page - 1) * size).limit(size)` and return `(data, count)`.

## Optional payload encryption (ENC_ACTIVE)

When `settings.ENC_ACTIVE == True`:

- Request bodies for `POST/PUT/PATCH` must be wrapped as:
  - `{ "hashedPayload": "<base64 AES ECB ciphertext>" }`
- `router/middleware.py` decrypts the payload before normal FastAPI parsing.
- `BaseResponse`/`BaseResponseFailed` encrypt the entire response payload and return:
  - `{ "data": "<encrypted>" }`

Design implication: don’t build endpoints that rely on reading raw request bodies outside FastAPI/Pydantic parsing.

## Operational endpoints

- `GET /monitoring/threadpool` exposes threadpool sizing and queue stats (best-effort).

## Checklist: add a new module/router

1) Create `dto/<module>.py` (request schemas and validators)
2) Create `service/<module>.py` (business logic; Mongo/Redis interactions)
3) Create `router/<module>.py`
   - `tag` from filename
   - `APIRouter(**router_param_builder(tag))`
   - Use `BaseResponse` + `MetadataSuccess` and `BaseResponseFailed` + `MetadataFailed`
   - Use `include_in_schema=is_include_schema(tag, "...")`
4) Register in `api.py` (`ROUTER_MODULES`)
5) Add any required env keys to `.env` / `.env.example` and `config/base.py` if you introduce new settings

## Verification (quick)

- [ ] Endpoints follow the existing path style for the module
- [ ] DTOs validate at boundaries; service assumes validated input
- [ ] Success responses use `BaseResponse` + `MetadataSuccess`
- [ ] List endpoints include `Pagination.count_total_pages(...)`
- [ ] Errors use `BaseResponseFailed` + `MetadataFailed` with appropriate HTTP status
- [ ] Router is registered in `api.py` and respects `--routers` / `ENABLED_ROUTERS`
- [ ] No secret leakage in error messages/logs
