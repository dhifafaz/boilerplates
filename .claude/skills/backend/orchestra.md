---
name: python-skills-orchestra
description: "Entry point for all Python/FastAPI backend skills. AI reads this first to select the correct skill template for the current task."
---

# Python / FastAPI — Skills Orchestra

> Read this file first. Never load other skill files blindly.
> Use the decision guide below to find the right section in `skill.md`.

## Directory Index

| File | Scope | Load When |
|------|-------|-----------|
| `skill.md` | FastAPI module development — routers, DTOs, services, auth, pagination, encryption | Load when building or extending any Python backend module |

## Reading Order

1. This file — identifies which skill and which section applies.
2. `skill.md` — concrete templates and step-by-step patterns.
3. `../rules/rules.md` — always apply rules alongside skills.

## Trigger Conditions

Load `skill.md` when you are:

- Scaffolding a new module (router + DTO + service)
- Implementing a new endpoint from scratch
- Wiring auth dependencies onto a route
- Configuring pagination for a list endpoint
- Setting up optional payload encryption (`ENC_ACTIVE`)
- Adding a new MongoDB collection or repository class
- Registering a new router in `api.py`

## Decision Guide — Which Section of `skill.md` to Use

| Task | Section in `skill.md` |
|------|-----------------------|
| New module end-to-end | "Checklist: add a new module/router" |
| Router + endpoint pattern | "Router + endpoint design" |
| DTO design (request body) | "DTO conventions (inputs)" |
| Success response wrapping | "Response envelope conventions → Success" |
| Failure / error response | "Response envelope conventions → Failure" |
| Pagination in list endpoint | "Response envelope conventions → Pagination pattern" |
| JWT auth dependency selection | "Auth & session conventions → Dependencies" |
| Multi-login vs single-login | "Auth & session conventions → Multi-login" |
| MongoDB query + pagination | "Services + database conventions" |
| Router enablement via CLI/env | "Runtime & configuration conventions" |
| Payload encryption | "Optional payload encryption (ENC_ACTIVE)" |
| Server startup command | "Runtime & configuration conventions → Run the server" |

## Template Map (What lives where)

| App Path | Purpose |
|----------|---------|
| `api.py` | App entrypoint, CLI arg parsing, router inclusion, middleware stack |
| `config/base.py` | `Setting` singleton — env + CLI overrides |
| `router/<module>.py` | FastAPI router, one file per feature |
| `dto/<module>.py` | Pydantic DTOs (camelCase fields) |
| `service/<module>.py` | Business logic; extends `BaseMongoRepository` |
| `models/` | `BaseResponse`, `BaseResponseFailed`, `MetadataSuccess`, `Pagination` |
| `auth/` | `auth_handler.py` (JWT sign/decode), `auth_bearer.py` (FastAPI deps) |
| `middleware/` | Rate limiting, `DecryptPayload` |
| `util/` | `mongo_query_builder`, crypto helpers, Redis/Mongo clients |

## When to Update This File

Add a row to the Directory Index table above whenever a new skill file is added to this folder.
