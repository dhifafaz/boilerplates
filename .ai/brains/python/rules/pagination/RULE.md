---
name: pagination
description: "Pagination and metadata rules for Python/FastAPI list endpoints. Load when implementing list/search endpoints or returning paginated data."
---

# Pagination & Metadata

---

## List Endpoint Pagination

All list endpoints MUST return pagination metadata via `MetadataSuccess.pagination`.

```py
from models.metadata import MetadataSuccess, Pagination

count = service.count(dto)
data  = service.find(dto)

return BaseResponse(
    data=data,
    metaData=MetadataSuccess(
        executionTime=get_execution_time(start_time),
        pagination=Pagination.count_total_pages(dto.size, count),
    ),
)
```

---

## FindDTO Fields

All search/list DTOs must extend `FindDTO` which provides the standard pagination fields:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `page` | `int` | `1` | Current page (1-indexed) |
| `size` | `int` | `10` | Items per page |
| `orderBy` | `str` | — | Sort field name |
| `orderType` | `str` | `"asc"` | `"asc"` or `"desc"` |

```py
from dto.shared import FindDTO

class FindProductDTO(FindDTO):
    categoryId: Optional[str] = None
    keyword: Optional[str] = None
```

---

## Pagination Response Shape

`Pagination.count_total_pages(size, total_count)` returns:

```json
{
  "page": 1,
  "size": 10,
  "totalPage": 5,
  "totalData": 50
}
```

This object is placed inside `metaData.pagination`.

---

## ExecutionTime is Always Required

Both success and failure responses MUST include `executionTime`:

```py
start_time = time()
# ... do work ...
metaData=MetadataSuccess(executionTime=get_execution_time(start_time))
```

Never omit `executionTime` even on simple endpoints.

---

## Forbidden Patterns

| Pattern | Reason |
|---------|--------|
| Returning a list without `pagination` in `metaData` | Client cannot determine total pages |
| Manually computing `totalPage` inline | Use `Pagination.count_total_pages(dto.size, count)` |
| Using `page` as 0-indexed | Standard is 1-indexed |
| Omitting `executionTime` from any response | Required in all metadata objects |
