---
name: response-envelope
description: "Mandatory rules for the standard response envelope in Python/FastAPI. Load when writing any endpoint, handling errors, or working with encryption middleware."
---

# Response Envelope

Every endpoint in this project MUST use the unified response envelope. No exceptions.

---

## Success Response

Always return `models.base_response.BaseResponse` with `models.metadata.MetadataSuccess`.

```py
from models.base_response import BaseResponse
from models.metadata import MetadataSuccess

return BaseResponse(
    data=data,
    metaData=MetadataSuccess(executionTime=get_execution_time(start_time)),
)
```

- `executionTime` is **camelCase** — do NOT invent `execution_time` or any other variant.
- `data` must be a typed model or serializable object — never a raw dict unless the endpoint is intentionally streaming/downloading.

---

## Failure Response

Always raise `fastapi.HTTPException` with `detail=BaseResponseFailed(...).dict()`.

```py
from models.base_response import BaseResponseFailed
from models.metadata import MetadataFailed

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

- Always include `executionTime` in both success and failure metadata.
- Use appropriate HTTP status codes via `status_code=`.

---

## Encryption Middleware

If `settings.ENC_ACTIVE == True`:

- Request bodies may be decrypted automatically by `router.middleware.DecryptPayload`.
- Responses may be encrypted automatically via `BaseResponse.dict()`.
- **Do not return raw dict** to bypass this — it breaks the encryption contract.

---

## Forbidden Patterns

| Pattern | Why Forbidden |
|---------|--------------|
| `return {"data": ..., "success": True}` | Bypasses envelope; misses metadata and encryption |
| Missing `executionTime` in any response | Breaks monitoring and client contract |
| `return str(error)` directly | Not wrapped in `BaseResponseFailed` |
| Using `execution_time` (snake_case) | Field name must be `executionTime` (camelCase) |
