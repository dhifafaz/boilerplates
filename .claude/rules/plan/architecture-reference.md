# Rules â€” Architecture Reference in Plan Documents

Applies to: `plan/00-blueprint.md`, `plan/01-sprint-planning.md`, `sprint.md`

---

## Allowed (High-Level Only)

- Framework names: `FastAPI (Python)`, `Rust (Axum)`, `Flutter (Dart)`, `React (TypeScript)`
- Database names: `MongoDB`, `Redis`
- General feature names: "user authentication", "file upload", "pagination", "real-time notifications"

## NOT Allowed in Plan Documents

| Category | Forbidden examples |
|---|---|
| Library names | `Pydantic`, `Motor`, `Zustand`, `react-hook-form`, `Provider`, `Riverpod` |
| ORM / repository specifics | `BaseMongoRepository`, `Services.mongo()`, `Motor AsyncIOMotorClient` |
| State management details | `useStore`, `useState`, `useQuery`, `ChangeNotifier` |
| Code-level details | function signatures, class names, import paths, config keys |
| HTTP specifics | endpoint paths, HTTP methods, status codes, DTO field names |

> These details belong in task file TODOs, not in sprint.md or sprint-planning.

## Where They Do Belong

| Detail | Correct location |
|---|---|
| Library choices, ORM patterns | `task-{nnn}-{name}.md` â†’ Notes or TODOs |
| API endpoint paths & methods | `docs/api-spec.md` |
| DB schema & field types | `docs/database-schema.md` |
| State management patterns | Stack rules (`rules/web/` or `rules/mobile/`) |
