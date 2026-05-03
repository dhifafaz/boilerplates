---
name: settings-environment
description: "Settings and environment configuration rules for Python/FastAPI. Load when accessing env vars, feature flags, or deployment configuration."
---

# Settings & Environment

---

## Always Use `settings`

Import config from `config.base`, never read `os.getenv()` directly in application code.

```py
# ✅ Correct
from config.base import settings

if settings.JWT_ACTIVE:
    ...

mongo_uri = settings.MONGO_URI
```

```py
# ❌ Wrong
import os
mongo_uri = os.getenv("MONGO_URI")
```

---

## Key Deployment Flags

| Flag | Effect |
|------|--------|
| `settings.JWT_ACTIVE` | Controls whether router-level JWT dependencies are active for all routers |
| `settings.ENC_ACTIVE` | Enables request decryption / response encryption middleware |
| `settings.IS_FUSION_APP` | Enables endpoint disabling via `middleware.DisabledEndpointMiddleware` and `router.EXLUDE_ENDPOINT` |
| `settings.ENABLED_ROUTERS` | Controls which router modules are loaded at startup |

Do not make per-endpoint checks against these flags — they are handled at the middleware/router-builder level.

---

## Adding New Environment Variables

1. Add the key to `config/base.py` with a type annotation and default.
2. Add the key to `.env.example` (or the shared env template).
3. Never hardcode values in application code — not even defaults for non-test code.

```py
# config/base.py
class Settings(BaseSettings):
    FEATURE_X_ENABLED: bool = False
    MAX_UPLOAD_SIZE_MB: int = 10
```

---

## Forbidden Patterns

| Pattern | Reason |
|---------|--------|
| `os.getenv("MONGO_URI")` in application code | Use `settings.MONGO_URI`; bypasses type safety and validation |
| Hardcoded connection strings or secrets | Must come from environment via `settings` |
| Checking `settings.JWT_ACTIVE` inside endpoint logic | Handled by `router_param_builder` — do not duplicate |
| Hardcoded feature flags (e.g. `if True:`) | Use `settings.*` flags for all toggleable behavior |
