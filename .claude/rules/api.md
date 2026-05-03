# API Contract & Design Patterns

Living document — update every time a new endpoint is implemented.
For per-feature task definitions, see `plan/active/feat-{name}.md`.

---

## Authentication

- **Scheme**: JWT Bearer Token — `Authorization: Bearer <token>`
- **Security name**: `JWTBearer` (for protected endpoints) and `JWTRefresh` (for token refresh)
- Protected endpoints MUST validate the token at middleware level — not in the controller.
- Token storage: Web → HttpOnly cookie or sessionStorage; Mobile → secure storage (flutter_secure_storage).
- Every protected endpoint must carry the security annotation: `[{ "JWTBearer": [] }]` in the OpenAPI spec.

---

## URL Structure Pattern

Required format: `/{resource}/{action}` (flat, not RESTful nested paths).

### Standard CRUD Actions

| Action | Method | Path | Body / Param |
|--------|--------|------|-------------|
| Create | POST | `/{resource}/add` | JSON body: `{Resource}DTO` |
| Update | PUT | `/{resource}/update` | JSON body: `Update{Resource}DTO` (includes `id`) |
| Delete | DELETE | `/{resource}/delete` | Query param: `?id={id}` |
| List (paginated) | POST | `/{resource}/get-all` | JSON body: `FindDTO` |
| Get by ID | GET | `/{resource}/get-one` | Query param: `?id={id}` |

### Nested Resources

Use slash separators for nested resources:

```
/ai/api/add
/ai/api/update
/ai/api/delete
/ai/api/get-all
/ai/api/get-one

/ai/assistant/features/add
/ai/assistant/features/get-all
```

### Custom Actions

For actions outside standard CRUD, add them as path actions:

```
/agent/update-skill      # custom action
/auth/google             # OAuth initiation
/auth/google/callback    # OAuth callback
/monitoring/threadpool   # monitoring endpoint
```

---

## DTO Naming Conventions

| DTO Type | Naming Pattern | Example |
|----------|---------------|---------|
| Create | `{Resource}DTO` | `AgentDTO`, `AIApiDTO`, `WorkspaceDTO` |
| Update | `Update{Resource}DTO` | `UpdateAgentDTO`, `UpdateAIApiDTO` |
| Find/List | `Find{Resource}DTO` or `FindDTO` | `FindAgentMentionDTO`, `FindDTO` |
| Special | Descriptive + `DTO` | `GoogleSSORequest`, `AgentConfig` |

---

## FindDTO — Standard Pagination & Filter

All `get-all` endpoints MUST use a `FindDTO` body (or extend from it):

```json
{
  "search": "string",
  "search_by": [],
  "operator": "AND | OR",
  "orderBy": "createdAt",
  "order": "desc | asc",
  "page": 1,
  "size": 10,
  "searchIgnoreSpecial": false,
  "workspaceId": "string",
  "organizationId": "string",
  "filters": []
}
```

- `search` — full-text search string
- `search_by` — array of field names to search in (empty = all fields)
- `operator` — logical operator for multi-condition filters (`AND` default)
- `orderBy` — field name for sorting (default: `createdAt`)
- `order` — sort direction (`desc` default)
- `page` — current page number (starts at 1)
- `size` — number of items per page (default: 10)
- `filters` — additional filter array (field-value pairs)
- `workspaceId` / `organizationId` — scoped context (optional)

Extend `FindDTO` for resources that need additional filters:

```python
class FindAgentMentionDTO(FindDTO):
    agent_id: Optional[str] = None
    mention_type: Optional[str] = None
```

---

## Field Naming Conventions

Use **camelCase** for fields in DTOs and response bodies:

```json
{
  "workspaceId": "string",
  "orderBy": "createdAt",
  "groupchatConfig": {},
  "searchIgnoreSpecial": false
}
```

Exceptions — use **snake_case** only for:
- OAuth/SSO authentication fields: `client_id`, `redirect_url`, `authorization_code`
- Standard metadata fields: `created_at`, `updated_at` (at the database layer)
- System query params: `search_by`

---

## Response Format

### Success Response

```json
200 OK
Content-Type: application/json

{ "data": ..., "message": "..." }
```

The success response body is flexible per endpoint — there is no mandatory wrapper for 200.
Use the most natural structure for the data being returned.

### Paginated Response

For `get-all` endpoints, return:

```json
{
  "data": [...],
  "total": 100,
  "page": 1,
  "size": 10,
  "totalPages": 10
}
```

### Error Response

All error responses MUST follow this format:

```json
{
  "code": 400,
  "message": "Human readable error message for UI",
  "details": "Technical specific error details (optional)"
}
```

### Validation Error (422)

Framework-level validation error (FastAPI/Pydantic):

```json
422 Unprocessable Entity
{
  "detail": [
    {
      "loc": ["body", "field_name"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

Every endpoint with a request body MUST define a `422` response in the OpenAPI spec.

---

## OpenAPI Spec Pattern

Every endpoint MUST follow this structure:

```json
"/{resource}/{action}": {
  "post": {
    "tags": ["{resource}"],
    "summary": "Human Readable Action Name",
    "operationId": "{action}_{resource}_{action}_{method}",
    "requestBody": {
      "content": {
        "application/json": {
          "schema": { "$ref": "#/components/schemas/{Resource}DTO" }
        }
      },
      "required": true
    },
    "responses": {
      "200": {
        "description": "Successful Response",
        "content": { "application/json": { "schema": {} } }
      },
      "422": {
        "description": "Validation Error",
        "content": {
          "application/json": {
            "schema": { "$ref": "#/components/schemas/HTTPValidationError" }
          }
        }
      }
    },
    "security": [{ "JWTBearer": [] }]
  }
}
```

### Tags

Use tags as resource groups. One resource = one tag. Examples:

```
agent, agentmention, ai api, ai assistant, auth, workspace, user, role, permission
```

Multi-word resources: use a space (not dash/underscore) — `"ai api"`, `"ai assistant"`.

---

## HTTP Method Usage

| Method | When to use |
|--------|-------------|
| `GET` | Read data without a body (get-one, monitoring, OAuth init) |
| `POST` | Create, or complex queries with a body (add, get-all, callbacks) |
| `PUT` | Full update — send the entire object including `id` in the body |
| `DELETE` | Delete a resource — send `id` via query param |

> `PATCH` is not used. Partial updates still use `PUT` with `Update{Resource}DTO` where all fields are optional.

---

## Security Declaration

```json
"securitySchemes": {
  "JWTBearer": { "type": "http", "scheme": "bearer" },
  "JWTRefresh": { "type": "http", "scheme": "bearer" }
}
```

- Public endpoints (login, OAuth): no `security` field
- Protected endpoints: `"security": [{ "JWTBearer": [] }]`
- Token refresh endpoints: `"security": [{ "JWTRefresh": [] }]`
- Dual-auth endpoints (fallback): `"security": [{ "JWTBearer": [] }, { "JWTBearer": [] }]`

---

## Backend Implementation Rules

- Validate JWT tokens in middleware, not in each route handler.
- Route handlers process business logic only.
- Use the repository pattern — never query directly from the controller.
- All `add` and `update` endpoints MUST return the saved data (not just `success: true`).
- All `delete` endpoints return `{ "deleted": true, "id": "..." }`.
- Use dependency injection for auth context (`current_user`) — injected automatically from the token.

---

## Endpoint Registry

| Method | Route | Description | Auth |
|--------|-------|-------------|------|
| POST | `/auth/login` | Login user, returns JWT | No |
| GET | `/auth/google` | Initiate Google OAuth | No |
| POST | `/auth/google/callback` | Google OAuth callback | No |
| GET | `/users/me` | Get current user profile | Yes |

> Add new endpoints to this table every time an API feature is implemented.
> Per-feature endpoints may be defined modularly in `plan/active/feat-{name}.md` during an active sprint.
