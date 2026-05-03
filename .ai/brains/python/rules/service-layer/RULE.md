---
name: service-layer
description: "Service layer rules for Python/FastAPI. Load when creating or modifying service files, repository access, or DB client usage."
---

# Service Layer Rules

The service layer owns **all business logic and data access**. Routers may not call DB clients directly.

---

## Responsibilities

- Execute domain logic: validation, transformation, orchestration.
- Access data via `service.BaseMongoRepository` and `service.Services` factories.
- Return typed data to the router — never build HTTP responses here.

---

## BaseMongoRepository

Prefer inheriting `BaseMongoRepository` for all Mongo collections:

```py
from service import BaseMongoRepository

class ProductService(BaseMongoRepository):
    def __init__(self):
        super().__init__()
        self.collection = self.get_collection("products")

    def add(self, dto: ProductDTO):
        doc = dto.dict()
        result = self.collection.insert_one(doc)
        return str(result.inserted_id)
```

- Use `get_collection(...)` to respect multi-db routing — do not hardcode collection names.
- Do not create ad-hoc `MongoClient()` instances inside service methods.

---

## Services Factory

Use `service.Services` to get pre-pooled clients:

```py
from service import Services

# MongoDB
db = Services.mongo()

# Redis (sync)
redis = Services.redis()

# Redis (async)
a_redis = Services.a_redis()

# Kafka producer for AI jobs
kafka = Services.kafka_producer_ai()
```

**No ad-hoc client creation.** Creating raw clients inside a method bypasses connection pooling and causes leaks.

---

## Error Propagation

- Services should raise exceptions (domain or standard Python) on failure.
- Do not catch exceptions inside services unless you need to transform or enrich the error.
- Let the router catch and wrap into `HTTPException` + `BaseResponseFailed`.

```py
# ✅ Correct — let error bubble up
def get(self, product_id: str):
    doc = self.collection.find_one({"_id": ObjectId(product_id)})
    if not doc:
        raise ValueError(f"Product {product_id} not found")
    return doc

# ❌ Wrong — swallowing the error
def get(self, product_id: str):
    try:
        doc = self.collection.find_one({"_id": ObjectId(product_id)})
        return doc
    except:
        return None
```

---

## Forbidden Patterns

| Pattern | Reason |
|---------|--------|
| `from pymongo import MongoClient; client = MongoClient(...)` inside a service method | Ad-hoc client creation breaks pooling |
| HTTP response construction (`return BaseResponse(...)`) inside a service | HTTP concerns belong in the router |
| Direct DB access in a router function | DB access belongs in `service/` |
| Business logic inside a router function | Belongs in `service/` |
| `import motor` or `import pymongo` directly in a router | All DB interaction through `Services.*` or `BaseMongoRepository` |
