# 🤖 AI Agent Rules: Fusion Base (Python FastAPI)

**READ AND ADHERE TO THESE RULES BEFORE WRITING A SINGLE LINE OF CODE!**

## 🛑 CORE RULES & ARCHITECTURE FLOW

1. **ALWAYS USE THE STANDARD RESPONSE ENVELOPE:**
   - Success MUST return `models.base_response.BaseResponse` with `models.metadata.MetadataSuccess`.
   - Failure MUST raise `fastapi.HTTPException` with `detail=models.base_response.BaseResponseFailed(...).dict()`.
   - Use `executionTime` (camelCase) in metadata — do NOT invent `execution_time`.

2. **DO NOT BYPASS ENCRYPTION & MIDDLEWARE CONTRACTS:**
   - If `settings.ENC_ACTIVE == True`, request bodies can be decrypted by `router.middleware.DecryptPayload` and responses can be encrypted by `BaseResponse.dict()`.
   - Don’t “return raw dict” unless the endpoint is intentionally streaming/downloading.

3. **ARCHITECTURE LAYER (THIS REPO):**
   - `router/` -> FastAPI routers (thin controllers). Define endpoints, validate input DTOs, call services, wrap responses.
   - `dto/` -> Pydantic request DTOs (and shared find/search DTOs).
   - `service/` -> Business logic + data access. Prefer `service.BaseMongoRepository` and `service.Services` factories.
   - `models/` -> Response wrappers (`BaseResponse`, `BaseResponseFailed`) and shared response models (`Metadata*`, `Pagination`).
   - `auth/` -> JWT validation + request mutation dependencies (`JWTBearer`, `JWTChangeUserId`, etc).
   - `middleware/` & `router/middleware.py` -> Cross-cutting concerns (rate limit, endpoint disabling, payload decrypt).
   - `exceptions/` -> Domain exceptions (e.g. `FusionBaseException`) and error categorization.

4. **ROUTING CONVENTIONS ARE NOT OPTIONAL:**
   - Each module in `router/<name>.py` MUST export a variable named `router`.
   - Router prefix/tags MUST be created with `util.helper.router_param_builder(tag)`.
   - Endpoint schema exposure MUST be gated with `util.helper.is_include_schema(tag, endpoint_name)`.

---

## 🏗️ STRICT GUIDELINES (ADAPTIVE)

### 1. FastAPI & Pydantic Conventions

- **Prefer DTO-first design:** Every endpoint body should be a `dto/*DTO` Pydantic model.
- **Keep DTO field naming consistent with existing DTOs** (mostly `camelCase`: `createdBy`, `orderBy`, etc).
- **Don’t silently change API shapes:** If you need a new response shape, add a DTO/model and use it consistently.

### 2. Router Design (Thin Controllers)

- Routers must be “glue code” only: validate input, call a service method, wrap into `BaseResponse`.
- Reuse router-level dependencies:
  - `router = APIRouter(**router_param_builder(tag))`
  - `deps = router.dependencies`
  - Then on specific endpoints: `dependencies=[*deps, Depends(...)]`
- Put **static routes above path-parameter routes** (e.g. `/{username}`) to avoid accidental shadowing.

**Canonical success template**

```py
@router.post("/add", include_in_schema=is_include_schema(tag, "add"))
def add(dto: SomeDTO):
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
```

### 3. Service Layer Rules

- **Routers MUST NOT directly call DB clients.** DB access belongs in `service/*`.
- Prefer the shared factories in `service.Services`:
  - `Services.mongo()`, `Services.redis()`, `Services.a_redis()`, `Services.kafka_producer_ai()`, etc.
- For Mongo collections, prefer inheriting `service.BaseMongoRepository` and use `get_collection(...)` to respect multi-db routing.
- **No ad-hoc client creation** (avoids leaking connections and breaks pooling).

### 4. Settings & Environment

- Prefer `from config.base import settings` over `os.getenv(...)`.
- Respect deployment flags:
  - `settings.JWT_ACTIVE` affects default router dependencies.
  - `settings.IS_FUSION_APP` can disable endpoints via `middleware.DisabledEndpointMiddleware` and `router.EXLUDE_ENDPOINT`.

### 5. Auth & Security

- Default auth is controlled by `router_param_builder(tag, jwt=True)`.
- Use the correct dependency for each use case:
  - `JWTBearer()` for simple authentication.
  - `JWTChangeUserId()` when the endpoint needs user/permission injected into headers/body.
  - `JWTRefresh()` for refresh-token routes.
- Avoid logging secrets (tokens, passwords). Follow existing masking patterns (e.g., `util.helper.censor_email`, password placeholders).

### 6. Pagination & Metadata

- List endpoints should return `Pagination.count_total_pages(dto.size, count)` in `MetadataSuccess.pagination`.
- Always populate:
  - `executionTime` for success and failure.
  - HTTP error codes via `HTTPException(status_code=...)`.

### 7. Async, Threading, and Performance

- `api.py` configures a threadpool as the default executor for the event loop.
- If you must call blocking code inside an async endpoint, use `await asyncio.to_thread(...)`.
- Do not introduce long CPU-bound loops in request handlers.

### 8. Logging & Observability

- Use `loguru.logger` for logs (avoid `print`).
- For complex query services (like config handler), follow the existing logging patterns (`service.logger_config_handler`, `logger_success`, `logger_error`).

---

## 📁 Naming Conventions & File Structuring

When adding a new feature/module, follow the established layout:

- **DTOs:** `dto/<feature>.py`
  - `FeatureDTO`, `UpdateFeatureDTO`, `FindFeatureDTO(FindDTO)`
- **Service:** `service/<feature>.py`
  - `class Feature(BaseMongoRepository): ...`
- **Router:** `router/<feature>.py`
  - `tag` derived from filename and `router = APIRouter(**router_param_builder(tag))`

If you add a new router module, it must be added to `ROUTER_MODULES` in `api.py` (or enabled via `settings.ENABLED_ROUTERS`).
