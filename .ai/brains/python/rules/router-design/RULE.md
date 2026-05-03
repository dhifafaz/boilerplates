---
name: router-design
description: "Router design and API routing naming conventions for Python/FastAPI. Primary reference: fusion-openapi.json. Load when creating routers, defining endpoint paths, or registering modules."
---

# Router Design & API Routing (Python / FastAPI)

> **Primary reference: `fusion-openapi.json`** at the project root.
> All path naming decisions must be derived from that file — not invented.

---

## APIRouter Setup (Mandatory)

Every `router/<name>.py` MUST follow this setup:

```py
from fastapi import APIRouter
from util.helper import router_param_builder, is_include_schema

tag = "feature"          # matches the filename: router/feature.py

router = APIRouter(**router_param_builder(tag))
deps   = router.dependencies
```

- Export a variable named exactly `router`.
- Prefix and tags are controlled by `router_param_builder(tag)` — never set manually.
- Gate every endpoint's schema visibility with `is_include_schema(tag, endpoint_name)`.

---

## Standard CRUD Paths

Derived from `fusion-openapi.json`. Every module follows this contract:

| Action | Method | Path | `id` location |
|--------|--------|------|--------------|
| Create | `POST` | `/<module>/add` | Request body |
| Update | `PUT` | `/<module>/update` | Request body |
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

> `get-all` is `POST` — not `GET` — because it carries a `FindDTO` body for filtering and pagination.
> `delete` and `get-one` pass `id` as a query param (`?id=<id>`), not a path segment.

---

## Canonical Endpoint Template

```py
from time import time
import traceback
from fastapi import APIRouter, HTTPException, Depends
from models.base_response import BaseResponse, BaseResponseFailed
from models.metadata import MetadataSuccess, MetadataFailed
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
        raise HTTPException(
            status_code=400,
            detail=BaseResponseFailed(
                metaData=MetadataFailed(
                    executionTime=get_execution_time(start_time),
                    message=str(error),
                )
            ).dict(),
        )


@router.delete("/delete", include_in_schema=is_include_schema(tag, "delete"))
def delete(id: str):        # id arrives as query param: DELETE /feature/delete?id=...
    start_time = time()
    try:
        data = service.delete(id)
        return BaseResponse(
            data=data,
            metaData=MetadataSuccess(executionTime=get_execution_time(start_time)),
        )
    except Exception as error:
        traceback.print_exc()
        raise HTTPException(status_code=400, detail=BaseResponseFailed(
            metaData=MetadataFailed(executionTime=get_execution_time(start_time), message=str(error))
        ).dict())


@router.post("/get-all", include_in_schema=is_include_schema(tag, "get-all"))
def get_all(dto: FindFeatureDTO):   # POST — body carries filter + pagination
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
def get_one(id: str):       # id arrives as query param: GET /feature/get-one?id=...
    ...
```

---

## Path Naming Rules

All segments derived from `fusion-openapi.json` patterns:

| Rule | Correct | Wrong |
|------|---------|-------|
| Segment case | `kebab-case` | `getAll`, `get_all` |
| Standard verbs | `add`, `update`, `delete`, `get-all`, `get-one` | `create`, `remove`, `list`, `fetch` |
| `id` on delete/get-one | Query param `?id=` | Path segment `/delete/{id}` |
| `id` on update | Inside request body | Path segment `/update/{id}` |
| Multi-word module path | `/<module-a>/<module-b>/add` | `/<module-a>-<module-b>/add` |
| No version prefix in sub-paths | `/add` | `/v2/add` |

---

## Multi-Word / Nested Modules

When a module has a parent namespace, use `/` as separator:

```
/ai/api/add          tag = "ai api"
/ai/assistant/add    tag = "ai assistant"
/coms/calls/add      tag = "coms calls"
/document/knowledge/add  tag = "document knowledge"
```

`router_param_builder("ai api")` handles the prefix automatically.

---

## Extended Action Endpoints

Non-standard operations follow the same `kebab-case` verb pattern:

| Category | Examples | Method |
|----------|---------|--------|
| Sub-field update | `update-status`, `update-connection`, `update-partial`, `multi-update` | `PUT` |
| Sub-field add | `add-multi`, `upload-file`, `upload-legal` | `POST` |
| Retrieval variants | `get-by-pattern`, `get-by-client`, `get-tags`, `get-fields`, `get-members` | `GET` or `POST` |
| Actions | `duplicate`, `move`, `close`, `start`, `stop`, `restart`, `force-stop`, `rollback` | `POST` or `PUT` |
| Sync / integrate | `sync-to-qdrant`, `sync-as-knowledge`, `share-to-workspace` | `POST` |
| Checks | `check-alias`, `check-duplicate`, `test-connection` | `GET` or `POST` |
| Auth-specific | `login`, `logout`, `refresh`, `verify`, `register` | `POST` / `DELETE` / `GET` |

All verbs are `kebab-case`. Use `POST` for actions that mutate state, `GET` for read-only checks.

---

## Path Parameters (Rare Exceptions)

Path params only for non-ID lookups or redirect routes:

```
GET  /user/{username}               ← lookup by human-readable key
GET  /settings/{type}/{reference_id}
GET  /shortlinks/goto/{shortCode}   ← redirect / permalink
GET  /knowledge/folder/get-directory/{type}
```

**Do not use path params for standard CRUD id.** Always use query param `?id=`.

---

## Route Ordering

Declare static routes before path-parameter routes to prevent Starlette shadowing:

```py
# Correct
@router.get("/get-one")       # static
@router.get("/get-by-email")  # static
@router.get("/{username}")    # path param last
```

---

## Auth

Default JWT auth is set at router level via `router_param_builder(tag, jwt=True)`.

```py
# All endpoints JWT-protected by default
router = APIRouter(**router_param_builder(tag, jwt=True))

# Public endpoint override — pass empty deps
@router.post("/login", dependencies=[], include_in_schema=is_include_schema(tag, "login"))
def login(dto: LoginDTO): ...
```

Endpoint-level dependency additions:

```py
@router.post("/admin", dependencies=[*deps, Depends(JWTChangeUserId())])
def admin_endpoint(dto: FeatureDTO): ...
```

---

## Module Registration

After creating `router/<feature>.py`, register in `api.py`:

```py
ROUTER_MODULES = [
    "router.feature",   # add here
]
```

---

## Forbidden Patterns

| Pattern | Reason |
|---------|--------|
| `DELETE /delete/{id}` as path param | The standard is `?id=` query param |
| `GET /get-all` | `get-all` must be `POST` — it carries a body |
| `GET /get/{id}` as path param | Use `GET /get-one?id=` |
| `PUT /update/{id}` as path param | Id belongs in the request body |
| Inventing verb names not in `fusion-openapi.json` | Derive from existing patterns |
| `router = APIRouter(prefix="...", tags=[...])` without `router_param_builder` | Prefix format is enforced by the helper |
| Missing `is_include_schema` on any endpoint | Schema exposure must be gated |
| Path-param route declared before static route | Causes route shadowing |
