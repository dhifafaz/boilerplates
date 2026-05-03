---
name: python-rules-orchestra
description: "Entry point for all Python/FastAPI backend rules. AI reads this first to decide which rule file to load."
---

# Python / FastAPI — Rules Orchestra

> Read this file first. Load only the specific rule file(s) relevant to your current task.
> Never load all files blindly.

## Directory Index

| File | Scope | Load When |
|------|-------|-----------|
| `api-design/RULE.md` | Routes, path naming, DTO payloads, response envelope | **Creating any endpoint, DTO, or router** — primary reference: `fusion-openapi.json` |
| `response-envelope/RULE.md` | BaseResponse / BaseResponseFailed envelope details | Debugging response shape, encryption middleware, metaData format |
| `architecture-layers/RULE.md` | Layer boundaries (router→dto→service→models) | Adding a new module, deciding where code belongs |
| `service-layer/RULE.md` | Business logic in `service/`, BaseMongoRepository | Creating or modifying service files, DB access patterns |
| `dto-conventions/RULE.md` | Pydantic DTO field rules, validation patterns | Deep-dive on DTO validation beyond what `api-design` covers |
| `auth-security/RULE.md` | JWTBearer/JWTChangeUserId/JWTRefresh, secret masking | Adding authentication, protected routes, secret handling |
| `dependency-constraints/RULE.md` | No additional installations for boilerplate code |
| `pagination/RULE.md` | Pagination.count_total_pages, FindDTO, metaData | Implementing list/search endpoints in detail |
| `settings-environment/RULE.md` | `config/base.py`, env flags | Accessing env vars, adding new settings, feature flags |
| `async-performance/RULE.md` | asyncio.to_thread, blocking calls, CPU-bound work | Writing async handlers, offloading blocking work |
| `logging/RULE.md` | loguru, PII masking, forbidden print() | Adding logs, debugging, observability |
| `file-naming/RULE.md` | snake_case files, class naming, module registration | Adding a new feature module or file |
| `testing/RULE.md` |  
| `virtual-environment/RULE.md` | Creating and using a virtual environment (`venv`) | Installing dependencies or setting up a new project |

## Reading Order

1. This file — establishes what is available and when to load it.
2. **Always load `api-design/RULE.md` first** for any endpoint or router work.
3. Load additional rule files as needed per task (see table above).

## Trigger Conditions

| Task | Files to Load |
|------|--------------|
| Creating a new endpoint or router | `api-design` ← always start here |
| Adding a new module | `api-design`, `architecture-layers`, `file-naming` |
| Implementing auth | `api-design`, `auth-security` |
| List / search endpoint | `api-design`, `pagination` |
| Service or DB logic | `service-layer`, `architecture-layers` |
| Response shape / envelope debugging | `response-envelope` |
| Async / performance work | `async-performance` |
| Logging / observability | `logging` |
| Config / env changes | `settings-environment` |

## Quick Forbidden Patterns (All Modules)

- ❌ DB access directly in a router function
- ❌ Business logic outside the service layer
- ❌ Missing `executionTime` in any response
- ❌ Raw `dict` return instead of `BaseResponse`
- ❌ Hardcoded secrets, tokens, or connection strings
- ❌ `print()` for logging — use `loguru.logger`
- ❌ Synchronous blocking calls inside `async def` without `asyncio.to_thread`
- ❌ Skipping `is_include_schema(tag, endpoint_name)` on endpoint schema exposure
- ❌ `DELETE /<module>/delete/{id}` — use `?id=` query param
- ❌ `GET /<module>/get-all` — must be `POST` with `FindDTO` body
- ❌ `id` in URL path for update/delete — always in body or query param

## New Module Checklist

```
1. dto/<module>.py        — FeatureDTO, UpdateFeatureDTO, FindFeatureDTO
2. service/<module>.py    — business logic; extend BaseMongoRepository
3. router/<module>.py     — thin controller; APIRouter(**router_param_builder(tag))
4. api.py                 — register in ROUTER_MODULES
5. config/base.py         — add new env keys if needed
```

## When to Update This File

Add a row to the Directory Index table above whenever a new `*/RULE.md` file is added to this folder.
