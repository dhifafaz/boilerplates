---
name: auth-security
description: "Auth and security rules for Python/FastAPI. Load when adding authentication, JWT handling, protected routes, or security-sensitive logic."
---

# Auth & Security

---

## JWT Dependency Selection

Pick the correct dependency based on what the endpoint needs:

| Dependency | Use When |
|------------|----------|
| `JWTBearer()` | Simple authentication — verify the token is valid |
| `JWTChangeUserId()` | Endpoint needs the authenticated user/permissions injected into headers or body |
| `JWTRefresh()` | Refresh-token routes only |

```py
from auth import JWTBearer, JWTChangeUserId, JWTRefresh

# Simple auth check
@router.get("/get-all", dependencies=[Depends(JWTBearer())])
def get_all(): ...

# Needs user identity injected
@router.post("/add", dependencies=[Depends(JWTChangeUserId())])
def add(dto: FeatureDTO): ...
```

---

## Default Auth via Router

Default auth for all endpoints in a router is set via `router_param_builder`:

```py
# All endpoints in this router require JWT by default
router = APIRouter(**router_param_builder(tag, jwt=True))
deps = router.dependencies

# Override for a specific endpoint (add extra dep on top of defaults)
@router.post("/admin-only", dependencies=[*deps, Depends(JWTChangeUserId())])
def admin_endpoint(): ...
```

Set `jwt=False` only for intentionally public routers (e.g., login, register, health check).

---

## Secret & Token Handling

- **Never log** tokens, passwords, refresh tokens, or any credentials.
- Follow existing masking helpers: `util.helper.censor_email(email)`, password placeholders.
- Do not store raw passwords anywhere — hash before persisting.
- Do not expose token values in response payloads.

```py
# ✅ Correct
logger.info(f"Login attempt for {censor_email(dto.email)}")

# ❌ Wrong
logger.info(f"Login attempt for {dto.email} with password {dto.password}")
```

---

## Middleware Flags

- `settings.JWT_ACTIVE` controls whether router-level JWT dependencies are active.
- `settings.IS_FUSION_APP` can disable endpoints via `middleware.DisabledEndpointMiddleware` and `router.EXLUDE_ENDPOINT`.
- Do not hard-check `settings.JWT_ACTIVE` inside endpoint logic — it is handled at middleware level.

---

## Forbidden Patterns

| Pattern | Reason |
|---------|--------|
| Manual token parsing inside an endpoint (`request.headers.get("Authorization")`) | Use the provided `JWTBearer` / `JWTChangeUserId` extractors |
| Logging `dto.password` or `token` values | Secret leakage |
| Public route without explicit `jwt=False` in `router_param_builder` | All routes are authenticated by default |
| Rolling your own JWT validation | Use the project's `auth/` module only |
