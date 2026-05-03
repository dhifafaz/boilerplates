| Name | Description |
|------|-------------|
| service | Mandatory rules for calling CRUD services. Enforces the flat services/ layout, createResourceService factory, the standard 5-endpoint pattern (/add, /get-all, /get-one, /update, /delete), and the api.service.ts dynamic helper for non-CRUD actions. |

> **Navigation:** [← orchestra](../orchestra.md)

---

# Service / CRUD Rule

> Single source of truth for how the frontend talks to the backend.

---

## File Structure (flat — no `modules/` subfolder)

```
src/services/
├── api-client.ts          ← Axios instance + interceptors (do not edit per-feature)
├── api-endpoints.ts       ← All API path constants
├── resource.service.ts    ← Generic `createResourceService` factory
├── api.service.ts         ← Dynamic `request()` + `uploadRequest()` for non-CRUD & custom actions
├── auth.service.ts        ← Custom service (non-CRUD shape)
└── {module}.service.ts    ← One file per domain resource
```

> ❗ Never recreate `src/services/modules/`. The flat structure is intentional — keeps imports short and prevents over-nesting.

---

## Endpoint Contract (CRUD)

Every CRUD module **must** follow this exact shape on the backend:

| Operation | Method   | Path              | Param Location |
|-----------|----------|-------------------|----------------|
| Create    | `POST`   | `{base}/add`      | request body (JSON) |
| List      | `POST`   | `{base}/get-all`  | request body (JSON) |
| Read one  | `GET`    | `{base}/get-one`  | query params |
| Update    | `PUT`    | `{base}/update`   | request body (JSON, includes `id`) |
| Delete    | `DELETE` | `{base}/delete`   | query params |

`get-all` is `POST` (not `GET`) because list filters are JSON arrays/objects.

---

## ✅ Do

| # | Rule | Reason |
|---|------|--------|
| 1 | Use `createResourceService<T, TCreate, TUpdate>(basePath)` for any module that follows the 5-endpoint contract | Eliminates duplication; one source of truth for HTTP shape |
| 2 | Place all endpoints in `api-endpoints.ts` using `UPPER_SNAKE_CASE` keys | Centralized, easy to refactor |
| 3 | Pass the base path via `API_ENDPOINTS.{MODULE}.BASE` | Avoids hardcoded strings |
| 4 | Define typed payloads (`I{Module}CreatePayload`, `I{Module}UpdatePayload`) co-located with the service file | Strict typing without polluting `src/types/` for module-specific shapes |
| 5 | Import the axios instance from `@/services/api-client` only | Interceptors (auth refresh, error normalization) must run for every request |
| 6 | Use `async/await` and let interceptor errors bubble — `useDataDisplay` / page hooks handle them | Single error pathway |
| 7 | For auth flows and tightly-typed module services, write a custom service object | Factory must not be bent to fit non-standard shapes |
| 8 | Use `request()` from `api.service.ts` for ad-hoc custom actions, nested paths, and one-off calls | Avoids creating a full service file for a single custom endpoint |
| 9 | Use `uploadRequest()` from `api.service.ts` for multipart/form-data uploads | Handles `Content-Type` header and progress callback consistently |

---

## ❌ Don't

| # | Anti-pattern | Why |
|---|--------------|-----|
| 1 | Re-implement 5 CRUD methods manually when the contract matches | Duplication; factory exists for this |
| 2 | Import `axios` directly or call `fetch()` | Bypasses interceptors → broken auth refresh, inconsistent errors |
| 3 | Hardcode URL paths inside service methods | Breaks when backend renames a path |
| 4 | Put module-specific payload types in `src/types/` | Bloats global types; only put truly shared types there |
| 5 | Wrap each call in `try/catch` and convert to `{loading, data, error}` | The interceptor + display hook already handle this — double handling masks bugs |
| 6 | Re-export `apiClient` from a service file | One canonical import path |
| 7 | Add `services/modules/` subfolder | Flat is the chosen convention |
| 8 | Import `apiClient` directly for ad-hoc custom actions | Use `request()` from `api.service.ts` instead — keeps call-site clean |
| 9 | Pass raw string paths to `request()` — always define them in `api-endpoints.ts` first | Prevents URL drift and makes refactoring safe |

---

## Canonical Examples

### Generic resource (factory)

```ts
// src/services/users.service.ts
import { createResourceService } from './resource.service';
import { API_ENDPOINTS } from './api-endpoints';
import type { IUser } from '@/types/models';

export interface IUserCreatePayload {
  username: string;
  email: string;
  password: string;
}

export interface IUserUpdatePayload {
  id: string;
  username?: string;
  email?: string;
}

export const usersService = createResourceService<
  IUser,
  IUserCreatePayload,
  IUserUpdatePayload
>(API_ENDPOINTS.USER.BASE);
```

### Custom service (non-CRUD shape)

```ts
// src/services/auth.service.ts
import apiClient from './api-client';
import { API_ENDPOINTS } from './api-endpoints';
import type { ApiResponse } from '@/types/api';
import type { IUser } from '@/types/models';

export interface ILoginPayload {
  email: string;
  password: string;
}

export const authService = {
  login: (data: ILoginPayload): Promise<ApiResponse<IUser>> =>
    apiClient.post(API_ENDPOINTS.AUTH.LOGIN, data),
  logout: (): Promise<ApiResponse<null>> =>
    apiClient.post(API_ENDPOINTS.AUTH.LOGOUT, {}),
  me: (): Promise<ApiResponse<IUser>> =>
    apiClient.get(API_ENDPOINTS.AUTH.ME),
};
```

### Dynamic / ad-hoc request (`api.service.ts`)

Use when the endpoint does not belong to any module's service file (custom action, one-off call, nested resource):

```ts
import { request, uploadRequest } from '@/services/api.service';
import { API_ENDPOINTS } from '@/services/api-endpoints';

// Custom action
await request({ path: API_ENDPOINTS.AGENT.UPDATE_SKILL, method: 'post', data: { skillId } });

// GET with query params
await request<IThreadPool>({ path: API_ENDPOINTS.MONITORING.THREADPOOL, method: 'get', params: { workspaceId } });

// File upload with progress
await uploadRequest('/files/upload', formData, (pct) => setProgress(pct));
```

> ❗ Always define the path in `api-endpoints.ts` first — never pass a raw string literal to `request()`.

---

## Definition of Done

- [ ] File lives in `src/services/{module}.service.ts` (flat — never `modules/`)
- [ ] Base path is referenced from `api-endpoints.ts`, not hardcoded
- [ ] CRUD modules use `createResourceService<T, TCreate, TUpdate>` — no manual reimplementation
- [ ] Custom (non-CRUD) module services import only from `./api-client` and `./api-endpoints`
- [ ] Ad-hoc / custom action calls use `request()` or `uploadRequest()` from `./api.service`
- [ ] All paths passed to `request()` come from `api-endpoints.ts` — no raw string literals
- [ ] Payload interfaces are defined in the same file with `I` prefix
- [ ] No `axios`/`fetch` import outside `api-client.ts`
- [ ] No `try/catch` wrapping inside the service — errors bubble to the consumer
