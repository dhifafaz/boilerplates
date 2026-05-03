---
name: dto-conventions
description: "Pydantic DTO design rules for Python/FastAPI. Load when creating or modifying request/response DTOs, input validation, or Pydantic models."
---

# DTO Conventions (FastAPI & Pydantic)

Every endpoint body must be a dedicated `dto/*DTO` Pydantic model. Never accept raw `dict` or untyped input at the API boundary.

---

## DTO-First Design

| DTO Type | Naming | Location |
|----------|--------|----------|
| Create payload | `FeatureDTO` | `dto/feature.py` |
| Update payload | `UpdateFeatureDTO` | `dto/feature.py` |
| Search / filter | `FindFeatureDTO(FindDTO)` | `dto/feature.py` |

Extend `FindDTO` from shared DTOs for list/search endpoints — do not reinvent pagination fields.

---

## Field Naming

- Use **camelCase** for all DTO fields: `createdBy`, `orderBy`, `pageSize`, `startDate`.
- Do **not** mix snake_case and camelCase in the same DTO.
- Keep field naming consistent with existing DTOs in the codebase.

```py
# ✅ Correct
class ProductDTO(BaseModel):
    productName: str
    categoryId: str
    createdBy: Optional[str] = None

# ❌ Wrong — snake_case field names
class ProductDTO(BaseModel):
    product_name: str
    category_id: str
```

---

## Validation

- Validate at the **DTO boundary** — not inside the service layer.
- Use Pydantic field validators (`@validator`, `@field_validator`) for complex validation.
- Use `Field(...)` for constraints like `min_length`, `max_length`, `ge`, `le`.

```py
from pydantic import BaseModel, Field, validator

class CreateUserDTO(BaseModel):
    email: str = Field(..., min_length=5, max_length=100)
    password: str = Field(..., min_length=8)

    @validator("email")
    def email_must_be_lowercase(cls, v):
        return v.lower()
```

---

## API Shape Stability

- **Do not silently change existing DTO shapes.** If a new field is needed, add it and ensure backward compatibility or version the endpoint.
- If a new response shape is required, create a new model and use it consistently — do not mutate existing response models.

---

## Forbidden Patterns

| Pattern | Reason |
|---------|--------|
| `def add(data: dict)` | Untyped input bypasses validation |
| Business logic inside a validator | Validators are for data shape, not domain rules |
| Validation inside service methods | Validation belongs at the DTO boundary |
| `snake_case` field names | All fields must be `camelCase` to match API contract |
| Reusing the same DTO for both create and update | Update DTOs should be separate with all-optional fields |
