---
description: Guide for defining MongoDB schema, format examples, and correct query patterns
---

# Database Specifications

## Naming Conventions
- **Database**: Table names and column names MUST use `snake_case` format (e.g., `user_profiles`, `created_at`).
- **Rust**: Struct and Enum names MUST use `PascalCase` (e.g., `UserProfile`), while variable/field names use `snake_case`.

## Schema Definition Format

Before creating a new collection, define it in `docs/database_schema.md` (Schema Registry):

```
Collection: collection_name
Fields:
  - _id: ObjectId (auto)
  - field_name: String (required)
  - other_field: Number (optional)
  - created_at: DateTime (auto)
  - updated_at: DateTime (auto)
Indexes:
  - { field_name: 1 } (unique)
  - { created_at: -1 }
Relations:
  - user_id → users._id
```

## Example Schema — Users

```
Collection: users
Fields:
  - _id: ObjectId (PK)
  - username: String
  - email: String (unique, sparse)
  - password_hash: String (required)
  - fullname: String
  - phone: String (required)
  - gender: String
  - about: String
  - image: String (URL)
  - status: String (Enum: "active" | "inactive" | "suspended")
  - date_of_birth: Int (Unix timestamp)
  - last_active: Int (Unix timestamp)
  - expired_date: Int (Unix timestamp)
  - multi_login: Boolean (default: false)
  - email_verified: Boolean (default: false)
  - address: Object { street, city, province, country, postal_code }
  - tags: Array<String>
  - additional: Object (free-form metadata)
  - created_by: String (ref → users._id)
  - permission_id: ObjectId (ref → permissions._id)
  - workspace_id: ObjectId (ref → workspaces._id)
  - group_id: ObjectId (ref → groups._id)
  - created_at: DateTime (default: now)
  - updated_at: DateTime (default: now)
```

## Example Schema — Workspaces

```
Collection: workspaces
Fields:
  - _id: ObjectId (PK)
  - name: String (required)
  - description: String
  - image: String (URL)
  - color: String (hex/CSS color)
  - url: String (slug or custom domain)
  - status: String (Enum: "active" | "inactive" | "archived")
  - personal: Boolean (default: false)
  - private: Boolean (default: false)
  - settings: Object (workspace configuration)
  - invite: Object { token, expiry, max_uses, allow_public }
  - created_by: String (ref → users._id)
  - updated_by: String (ref → users._id)
  - organization_id: ObjectId (ref → organizations._id)
  - dashboard_id: ObjectId (ref → dashboards._id)
  - created_at: DateTime (default: now)
  - updated_at: DateTime (default: now)
```

## Example Schema — Auth

```
Collection: auth
Fields:
  - _id: ObjectId (PK)
  - email: String (unique, sparse)
  - password: String (required)
```

## Example Schema — Permissions

```
Collection: permissions
Fields:
  - _id: ObjectId (PK)
  - name: String (required)
  - description: String
  - alias: String (unique, slug-friendly)
  - type: String (Enum: "role" | "policy" | "custom")
  - main_page: String (default route after login)
  - role_position: String
  - image: String (URL)
  - change_application: Boolean (default: false)
  - privileges: Object | Array (access definitions per module)
  - created_by: String (ref → users._id)
  - parent_id: ObjectId (ref → permissions._id, for hierarchy)
  - dashboard_id: ObjectId (ref → dashboards._id)
  - workspace_id: ObjectId (ref → workspaces._id)
  - created_at: DateTime (default: now)
  - updated_at: DateTime (default: now)
```

## Example Schema — Group

```
Collection: groups
Fields:
  - _id: ObjectId (PK)
  - name: String (required)
  - description: String
  - image: String (URL)
  - parent_id: ObjectId (ref → groups._id, for subgroup)
  - dashboard_id: ObjectId (ref → dashboards._id)
  - connection_group_id: ObjectId (reference to external group)
  - settings: Object (display/behavior configuration)
  - personalization: Object (visual preferences per group)
  - filters: Array<Object> (default data filters for group members)
  - created_at: DateTime (default: now)
  - updated_at: DateTime (default: now)
```

## Schema Visualization (ERD)

Use Mermaid.js blocks to visualize the ERD whenever a new schema is added or relations change:

```mermaid
erDiagram
    COLLECTION_NAME {
        ObjectId _id PK
        String field_name
        DateTime created_at
        DateTime updated_at
    }
    COLLECTION_NAME ||--o{ OTHER_COLLECTION : "references"
```

---

## Schema Registry

> Register all active collections here. Update whenever a schema is added or changed.

*(no collections yet — add when the first feature is implemented)*
