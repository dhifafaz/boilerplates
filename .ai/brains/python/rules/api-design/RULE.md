---
name: api-design
description: "API design reference for Python/FastAPI: routing conventions, DTO payload patterns, and response envelope. Primary reference: fusion-openapi.json. Load when creating any endpoint, DTO, or router."
---

# API Design (Python / FastAPI)

> **Primary reference: `fusion-openapi.json`** at the project root.
> All path, payload, and response decisions must follow the patterns in that file.

---

## 1. Router Setup (Mandatory)

```py
from fastapi import APIRouter
from util.helper import router_param_builder, is_include_schema

tag    = "feature"          # matches filename: router/feature.py
router = APIRouter(**router_param_builder(tag))
deps   = router.dependencies
```

- Export variable must be named `router`.
- Prefix and tags are set by `router_param_builder(tag)` — never hardcode.
- Every endpoint must include `include_in_schema=is_include_schema(tag, "endpoint-name")`.

---

## 2. Standard CRUD Routes

Derived from `fusion-openapi.json` — all modules follow this exact contract:

| Action | Method | Path | `id` location |
|--------|--------|------|---------------|
| Create | `POST` | `/<module>/add` | Request body |
| Update | `PUT` | `/<module>/update` | Request body field `id` |
| Delete | `DELETE` | `/<module>/delete` | Query param `?id=` |
| List / Filter | `POST` | `/<module>/get-all` | — (body = FindDTO) |
| Get single | `GET` | `/<module>/get-one` | Query param `?id=` |

```py
@router.post("/add",     include_in_schema=is_include_schema(tag, "add"))
@router.put("/update",   include_in_schema=is_include_schema(tag, "update"))
@router.delete("/delete",include_in_schema=is_include_schema(tag, "delete"))
@router.post("/get-all", include_in_schema=is_include_schema(tag, "get-all"))
@router.get("/get-one",  include_in_schema=is_include_schema(tag, "get-one"))
```

> `get-all` is **POST** — it carries a `FindDTO` body for filtering and pagination.
> `delete` and `get-one` pass `id` as a **query param**, not a path segment.

---

## 3. Path Naming Rules

| Rule | Correct | Wrong |
|------|---------|-------|
| Segment case | `kebab-case` | `getAll`, `get_all` |
| Standard verbs | `add`, `update`, `delete`, `get-all`, `get-one` | `create`, `remove`, `list`, `fetch`, `get-by-id` |
| `id` for delete / get-one | `?id=` query param | `/<module>/delete/{id}` |
| `id` for update | Inside request body | `/<module>/update/{id}` |
| Multi-word module | `/<ns>/<module>/add` (slash separator) | `/<ns>-<module>/add` |
| No version prefix | `/add` | `/v2/add` |

**Multi-word / nested modules** (slash separator, matches OpenAPI tags):

```
/ai/api/add          →  tag = "ai api"
/ai/assistant/add    →  tag = "ai assistant"
/coms/calls/add      →  tag = "coms calls"
/document/knowledge/add  →  tag = "document knowledge"
```

---

## 4. Extended Action Endpoints

All non-CRUD operations use the same `kebab-case` verb pattern. The full list below is derived from `fusion-openapi.json`:

| Category | Paths (verb part) | Method |
|----------|-------------------|--------|
| Partial / batch update | `update-status`, `update-connection`, `update-partial`, `multi-update`, `update-menu` | `PUT` |
| Batch create | `add-multi`, `upload-file`, `upload-legal` | `POST` |
| Bulk | `bulk-operation` | `POST` |
| Retrieval variants | `get-by-pattern`, `get-by-client`, `get-by-email`, `get-tags`, `get-fields`, `get-members`, `get-one`, `get-all-log` | `GET` or `POST` |
| Actions / lifecycle | `duplicate`, `move`, `close`, `start`, `stop`, `restart`, `force-stop`, `rollback`, `execute`, `execute-sse` | `POST` or `PUT` |
| Sync / share | `sync-to-qdrant`, `sync-as-knowledge`, `share-to-workspace`, `use-to-application` | `POST` |
| Checks / validation | `check-alias`, `check-duplicate`, `test-connection`, `test-hook`, `access-check`, `validate` | `GET` or `POST` |
| Auth-specific | `login`, `logout`, `refresh`, `verify`, `register`, `verify-email`, `resend` | `POST` / `DELETE` / `GET` |
| Import / Export | `import`, `download`, `extract-from-file` | `POST` or `GET` |

Rule: use **POST** for actions that mutate state; **GET** for read-only checks.

---

## 5. Path Parameters (Rare — Exceptions Only)

Path params appear **only for non-ID lookups** (human-readable key, type slug, redirect):

```
GET  /user/{username}
GET  /settings/{type}/{reference_id}
GET  /shortlinks/goto/{shortCode}
GET  /knowledge/folder/get-directory/{type}
GET  /ticket/statistic/{type}
```

**Never use path params for standard CRUD `id`.** Always use query param `?id=`.

---

## 6. Canonical Endpoint Templates

```py
from time import time
import traceback
from fastapi import APIRouter, HTTPException
from models.base_response import BaseResponse, BaseResponseFailed
from models.metadata import MetadataSuccess, MetadataFailed, Pagination
from util.helper import router_param_builder, is_include_schema, get_execution_time

tag    = "feature"
router = APIRouter(**router_param_builder(tag))
deps   = router.dependencies


@router.post("/add", include_in_schema=is_include_schema(tag, "add"))
def add(dto: FeatureDTO):
    start_time = time()
    try:
        data = service.add(dto)
        return BaseResponse(
            data=data,
            metaData=MetadataSuccess(executionTime=get_execution_time(start_time)),
        )
    except Exception as error:
        traceback.print_exc()
        raise HTTPException(status_code=400, detail=BaseResponseFailed(
            metaData=MetadataFailed(executionTime=get_execution_time(start_time), message=str(error))
        ).dict())


@router.put("/update", include_in_schema=is_include_schema(tag, "update"))
def update(dto: UpdateFeatureDTO):   # id is a field inside UpdateFeatureDTO
    ...


@router.delete("/delete", include_in_schema=is_include_schema(tag, "delete"))
def delete(id: str):                 # DELETE /feature/delete?id=...
    ...


@router.post("/get-all", include_in_schema=is_include_schema(tag, "get-all"))
def get_all(dto: FindFeatureDTO):    # POST with body — carries filters + pagination
    start_time = time()
    try:
        count = service.count(dto)
        data  = service.find(dto)
        return BaseResponse(
            data=data,
            metaData=MetadataSuccess(
                executionTime=get_execution_time(start_time),
                pagination=Pagination.count_total_pages(dto.size, count),
            ),
        )
    except Exception as error:
        traceback.print_exc()
        raise HTTPException(status_code=400, detail=BaseResponseFailed(
            metaData=MetadataFailed(executionTime=get_execution_time(start_time), message=str(error))
        ).dict())


@router.get("/get-one", include_in_schema=is_include_schema(tag, "get-one"))
def get_one(id: str):                # GET /feature/get-one?id=...
    ...
```

---

## 7. DTO (Payload) Patterns

Derived from 394 schemas in `fusion-openapi.json`.

### 7a. Create DTO — `<Feature>DTO`

```py
# dto/feature.py
from pydantic import BaseModel
from typing import Optional, List, Any

class FeatureDTO(BaseModel):
    name:        Optional[str]  = None
    description: Optional[str]  = None
    workspaceId: Optional[str]  = None
    config:      Optional[dict] = None
    tags:        Optional[List[Any]] = None
    createdBy:   Optional[str]  = None
    updatedBy:   Optional[str]  = None
```

- All fields use **camelCase** (97%+ of OpenAPI fields are camelCase).
- Fields are **optional with `None` default** unless the schema has an explicit `required` array.
- snake_case only for special integration fields: `search_by`, `client_id`, `redirect_url`, `authorization_code` (OAuth/external-system params).

### 7b. Update DTO — `Update<Feature>DTO`

```py
class UpdateFeatureDTO(BaseModel):
    id:          Optional[str]  = None   # id of the document to update — in body, not path
    name:        Optional[str]  = None
    description: Optional[str]  = None
    workspaceId: Optional[str]  = None
    updatedBy:   Optional[str]  = None
```

- Always includes `id` field (the record to update).
- All other fields optional — partial update semantics.

### 7c. Find DTO — `Find<Feature>DTO` (extends `FindDTO`)

```py
class FindFeatureDTO(BaseModel):
    # --- inherited from FindDTO base ---
    search:              Optional[str]       = None
    search_by:           Optional[List[Any]] = []     # snake_case — preserved from base
    operator:            Optional[str]       = None
    orderBy:             Optional[str]       = "createdAt"
    order:               Optional[str]       = "desc"
    page:                Optional[int]       = 1
    size:                Optional[int]       = 10
    searchIgnoreSpecial: Optional[bool]      = False
    workspaceId:         Optional[str]       = None
    filters:             Optional[List[Any]] = []
    organizationId:      Optional[str]       = None
    # --- module-specific filters ---
    name:                Optional[str]       = None   # example: filter by name
    createdBy:           Optional[str]       = None   # example: filter by creator
```

`search_by` and `filters` are snake_case — this is the intentional exception from the base schema.

---

## 8. Response Envelope

Every endpoint returns the same unified envelope:

**Success:**
```json
{
  "success": true,
  "data": <any>,
  "metaData": {
    "executionTime": 42,
    "pagination": {
      "page": 1, "size": 10, "totalPage": 5, "totalData": 50
    }
  }
}
```
`pagination` only on list endpoints.

**Failure:**
```json
{
  "success": false,
  "data": null,
  "metaData": {
    "executionTime": 12,
    "message": "error description"
  }
}
```

- `executionTime` (camelCase) is **required** in every response — success or failure.
- `metaData` (camelCase) — never `metadata` or `meta_data`.
- Never return a raw dict, raw string, or status code without this envelope.

---

## 9. Auth

Default: all endpoints require `JWTBearer` unless explicitly set to public.

```py
# JWT for all endpoints in this router
router = APIRouter(**router_param_builder(tag, jwt=True))

# Override — public endpoint (e.g. login)
@router.post("/login", dependencies=[], include_in_schema=is_include_schema(tag, "login"))
def login(dto: LoginDTO): ...

# Add extra dependency on top of defaults
@router.post("/admin", dependencies=[*deps, Depends(JWTChangeUserId())])
def admin(dto: FeatureDTO): ...
```

Security schemes from OpenAPI:
- `JWTBearer` — standard auth, Bearer token
- `JWTRefresh` — refresh-token routes only

---

## 10. Route Ordering

Declare static routes **before** path-parameter routes:

```py
@router.get("/get-one")      # static — first
@router.get("/get-by-email") # static — first
@router.get("/{username}")   # path param — last
```

---

## 11. Module Registration

```py
# api.py
ROUTER_MODULES = [
    "router.feature",   # add here after creating router/feature.py
]
```

---

## Forbidden Patterns

| Pattern | Reason |
|---------|--------|
| `DELETE /delete/{id}` | Standard is `?id=` query param |
| `GET /get-all` | Must be `POST` — it carries a `FindDTO` body |
| `GET /get-one/{id}` | Use `GET /get-one?id=` |
| `PUT /update/{id}` | `id` belongs inside the request body |
| Verb names not in OpenAPI | Derive from `fusion-openapi.json`, do not invent |
| `router = APIRouter(prefix=...)` without helper | Must use `router_param_builder` |
| Missing `is_include_schema` | Schema exposure must be gated |
| Path-param route before static route | Causes route shadowing in Starlette |
| camelCase `metaData` spelled as `metadata` | Must match envelope contract exactly |
| `executionTime` spelled as `execution_time` | Must be camelCase |
| snake_case DTO fields (except `search_by`, OAuth params) | Use camelCase |
