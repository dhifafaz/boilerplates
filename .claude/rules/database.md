# Database Standard

## Stack

- **Primary**: MongoDB (NoSQL)
- **Cache/Session**: Redis
- **ORM (Rust)**: Sea-ORM atau SQLx
- **ORM (Python)**: SQLAlchemy (Motor untuk async)

## Naming Conventions

- Nama collection/tabel dan kolom: `snake_case` (contoh: `user_profiles`, `created_at`)
- Rust Struct/Enum: `PascalCase` (contoh: `UserProfile`)
- Rust variable/field: `snake_case`

## Rules

- Definisikan schema baru di bagian Schema Registry di bawah sebelum implementasi.
- Wajib gunakan timestamps `created_at` dan `updated_at` di setiap collection.
- Jangan query langsung dari controller — lewat repository layer.
- Gunakan index untuk field yang sering di-query atau di-filter.
- Hindari N+1 query — gunakan aggregation atau batch query.
- Simpan password hanya dalam bentuk hash (bcrypt/argon2), tidak pernah plain text.
- Ikuti aturan migrasi database dengan ketat — pastikan sinkronisasi tipe data Rust ↔ schema.

## Schema Definition Format

Sebelum membuat collection baru, definisikan di bagian Schema Registry di bawah:

```
Collection: nama_collection
Fields:
  - _id: ObjectId (auto)
  - field_name: String (required)
  - created_at: DateTime (auto)
  - updated_at: DateTime (auto)
Indexes:
  - { field_name: 1 } (unique)
Relations:
  - other_id → other_collection._id
```

## Schema Visualization (ERD)

Gunakan blok Mermaid.js untuk memvisualisasikan ERD setiap ada schema baru atau perubahan relasi:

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

> Daftarkan semua collection aktif di sini. Update setiap kali ada penambahan atau perubahan schema.

*(belum ada collection — tambahkan saat fitur pertama diimplementasi)*
