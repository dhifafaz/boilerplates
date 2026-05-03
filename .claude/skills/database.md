---
description: Panduan mendefinisikan schema MongoDB, contoh format, dan pola query yang benar
---

# Skill: Database Schema & Query

## Schema Definition Format

Sebelum membuat collection baru, definisikan di `rules/database.md` (Schema Registry):

```
Collection: nama_collection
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

## Contoh Schema — Users

```
Collection: users
Fields:
  - _id: ObjectId
  - email: String (required, unique)
  - password_hash: String (required)
  - full_name: String (required)
  - role: Enum ["admin", "user"] (default: "user")
  - is_active: Boolean (default: true)
  - created_at: DateTime
  - updated_at: DateTime
Indexes:
  - { email: 1 } unique
Relations:
  - files._id (1:N)
```

## Contoh Schema — Files

```
Collection: files
Fields:
  - _id: ObjectId
  - user_id: ObjectId (required, ref: users)
  - filename: String (required)
  - original_name: String (required)
  - mime_type: String (required)
  - size: Number (bytes, required)
  - storage_path: String (required)
  - is_public: Boolean (default: false)
  - created_at: DateTime
  - updated_at: DateTime
Indexes:
  - { user_id: 1 }
  - { created_at: -1 }
```

## Rust — MongoDB Query Pattern (Sea-ORM / mongodb crate)

```rust
// Find dengan filter
let filter = doc! { "user_id": user_id, "is_active": true };
let files = collection.find(filter, None).await?;

// Insert
let doc = doc! {
    "user_id": user_id,
    "filename": filename,
    "created_at": DateTime::now(),
};
collection.insert_one(doc, None).await?;

// Update
let filter = doc! { "_id": id };
let update = doc! { "$set": { "is_active": false, "updated_at": DateTime::now() } };
collection.update_one(filter, update, None).await?;
```

## Python — MongoDB Query Pattern (Motor/PyMongo)

```python
# Find
files = await db.files.find({"user_id": user_id}).sort("created_at", -1).to_list(100)

# Insert
result = await db.files.insert_one({
    "user_id": user_id,
    "filename": filename,
    "created_at": datetime.utcnow(),
})

# Update
await db.files.update_one(
    {"_id": ObjectId(id)},
    {"$set": {"updated_at": datetime.utcnow()}}
)
```

## Redis — Session/Cache Pattern

```rust
// Set dengan TTL (Rust)
redis_client.set_ex(format!("session:{}", user_id), token, 3600).await?;

// Get
let token: Option<String> = redis_client.get(format!("session:{}", user_id)).await?;

// Delete (logout)
redis_client.del(format!("session:{}", user_id)).await?;
```

## MongoDB Init Script (`mongo-init.js`)

Place at project root. Mounted by Docker at `docker-entrypoint-initdb.d/` — runs once on first container creation.

```js
db = db.getSiblingDB(process.env.MONGO_INITDB_DATABASE || 'appdb');

db.createUser({
  user: process.env.MONGO_APP_USER || 'appuser',
  pwd:  process.env.MONGO_APP_PASS || 'apppassword',
  roles: [{ role: 'readWrite', db: db.getName() }]
});

// Collections (MongoDB auto-creates on first insert — declare here for init indexes)
db.createCollection('users');
db.createCollection('sessions');

// Indexes
db.users.createIndex({ email: 1 }, { unique: true });
db.users.createIndex({ username: 1 }, { unique: true });
db.sessions.createIndex({ expires_at: 1 }, { expireAfterSeconds: 0 });
```

Rules:
- Never hardcode credentials — use `process.env.*` from the env file
- Keep collections list in sync with Schema Registry in `rules/database.md`
- Add TTL index on `expires_at` for any session/token collection

---

## Anti-Pattern

| ❌ Jangan | ✅ Lakukan |
|-----------|-----------|
| Query langsung dari controller | Lewat repository layer |
| Field tanpa index pada kolom yang sering di-filter | Tambahkan index |
| N+1 query (loop query dalam loop) | Gunakan `$in` atau aggregation |
| Simpan password plain text | Hash dengan bcrypt/argon2 |
| `unwrap()` pada query result (Rust) | Gunakan `?` operator |
