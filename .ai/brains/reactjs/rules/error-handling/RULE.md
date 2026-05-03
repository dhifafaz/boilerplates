| Name | Description |
|------|-------------|
| error-handling | Mandatory rules for handling errors across the entire React + TypeScript project. Covers exceptions, validation, state, UI, business logic, security, concurrency, and cleanup. |

> **Navigation:** [← orchestra](../orchestra.md) · **How-to:** [error-handling/SKILL.md](../../skills/error-handling/SKILL.md)

---

## Exception Handling

| ✅ Rule | ❌ Forbidden |
|--------|------------|
| Wrap all async operations in `try-catch` | Empty `catch {}` block |
| Type-check error before accessing properties: `error instanceof AxiosError` | `catch (error: any)` — use `unknown` and narrow |
| Centralize error normalization in `src/utils/handleApiError()` | `error.message` without type checking |
| Wrap route-level components in `<ErrorBoundary>` | `console.error` as the only error strategy |
| Log errors to monitoring service (Sentry) in catch block | No `<ErrorBoundary>` on critical components |
| Rethrow errors the current layer cannot handle | Swallowing errors in service files silently |

---

## Validation Handling

| ✅ Rule | ❌ Forbidden |
|--------|------------|
| Validate all form inputs with Yup schema before submission | Trusting API responses without shape validation |
| Validate API response shapes at the boundary before use | `as SomeType` cast on unvalidated API response |
| Sanitize all user input before rendering to DOM | `dangerouslySetInnerHTML` with user content |
| Use type guards to narrow `unknown` types before use | Skipping client-side validation (server-only) |
| Show field-level errors inline adjacent to the input | Complex validation inside render functions |
| Validate at entry point — not deep inside business logic | |

---

## State Handling

| ✅ Rule | ❌ Forbidden |
|--------|------------|
| Model async state with 4 explicit statuses: `idle` / `loading` / `success` / `error` | Boolean `isError` without storing the error message |
| Store error message alongside flag: `{ error: string \| null }` | Leaving stale error visible after successful retry |
| Reset error state before retrying | `data === null` meaning both "loading" and "empty" |
| Use optimistic updates only with a reliable rollback strategy | Optimistic updates without rollback on failure |
| Treat async state as potentially `null` until confirmed | Storing server state in Zustand instead of React Query |
| Separate server state (React Query) from client UI state (Zustand) | |

---

## UI Handling

| ✅ Rule | ❌ Forbidden |
|--------|------------|
| Display server/global errors at top of section with `<Alert variant="destructive" />` | Blank screen when data is empty or fails |
| Display field errors inline with `<FormMessage />` | Toast for critical errors requiring user action |
| Provide empty state UI when list has zero items | Raw technical messages to user (`AxiosError: ...`) |
| Use toast only for transient non-critical feedback | Same error message for every failure type |
| Show loading skeleton/spinner during async operations | Error and success states displayed simultaneously |
| Provide retry action on error states where possible | No loading indicator during async operations |
| `<ErrorBoundary>` fallback must be meaningful — not a blank screen | |

---

## Business Rule Handling

| ✅ Rule | ❌ Forbidden |
|--------|------------|
| Enforce business rules early — at UI layer before service call | Relying solely on server to enforce rules |
| Use guard clauses (early returns) over deeply nested conditionals | Generic `new Error('Something went wrong')` for violations |
| Throw descriptive custom error classes: `InsufficientPermissionsError` | Business rule checks inside JSX render logic |
| Disable UI actions that violate rules rather than allowing then rejecting | Allow forbidden actions then show error after |

---

## Security Handling

| ✅ Rule | ❌ Forbidden |
|--------|------------|
| Handle `401` globally in Axios interceptor → redirect to login | Individual 401/403 handling per component |
| Handle `403` → redirect to "Access Denied" page | `localStorage` for tokens without security consideration |
| Clear all auth tokens and state on logout/session expiry | Logging tokens, passwords, or PII to console |
| Never log sensitive data (tokens, passwords, PII) | Detailed server error messages (stack traces) in UI |
| Protect routes with `<AuthGuard>` and `<RoleGuard>` at router level | UI-only permission checks without service-layer guard |
| Validate permissions at both UI layer and service layer | |

---

## Concurrency Handling

| ✅ Rule | ❌ Forbidden |
|--------|------------|
| Use `AbortController` to cancel in-flight requests on unmount | API requests on every keystroke without debouncing |
| Debounce search inputs and high-frequency interactions (300ms) | Ignoring component unmount during async operations |
| Use React Query `enabled` flag to conditionally prevent requests | No protection against duplicate form submissions |
| Guard against race conditions using request IDs or flags | Assuming async operations resolve in trigger order |
| Disable interactive elements during in-flight requests | |

---

## Cleanup Handling

| ✅ Rule | ❌ Forbidden |
|--------|------------|
| Return cleanup function from `useEffect` for listeners/timers/subscriptions | Event listeners in `useEffect` without cleanup |
| Cancel pending async operations in `useEffect` cleanup | `setInterval` without clearing in cleanup |
| Clear `setInterval`/`setTimeout` IDs in cleanup | No cleanup for WebSocket/EventEmitter subscriptions |
| Unsubscribe from WebSocket/EventEmitter/store subscriptions on unmount | Sensitive user data in state after logout |
| Clear sensitive data from memory when session ends | |

---

## Additional Notes

- Centralize error normalization → `handleApiError(error: unknown): AppError` in `src/utils/`
- Define shared `AppError` type in `src/types/`: `{ message: string; code?: string; statusCode?: number }`
- Never hide errors from monitoring — even if handled gracefully in UI, always send to Sentry
- `<ErrorBoundary>` catches render-time errors only — async errors require explicit `try-catch`
