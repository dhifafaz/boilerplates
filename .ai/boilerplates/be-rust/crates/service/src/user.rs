use chrono::{TimeZone, Utc};
use be_auth::password::{hash_password, verify_password};
use be_config::AppConfig;
use be_core::{get_md5, pagination::Pagination, BeError, BeResult};
use be_db::collection;
use be_dto::user::{
    ChangePasswordDto, CreateUserDto, FindUserDto, ResetPasswordDto, UpdateUserDto,
};
use mongodb::{
    bson::{self, doc, Bson, Document},
    options::FindOptions,
};
use serde_json::Value;
use tracing::info;

// ---------------------------------------------------------------------------
// UserService
// ---------------------------------------------------------------------------

/// Handles all business logic for the `/user/*` endpoints.
///
/// Mirrors `source/service/user.py`.  External integrations (Keycloak,
/// Systia) are omitted in Phase 1 — they will be added in a later phase.
pub struct UserService {
    db_name: String,
    col_name: String,
}

impl UserService {
    pub fn new(config: &AppConfig) -> Self {
        Self {
            db_name: config.mongo_db.clone(),
            col_name: config.collections.user.clone(),
        }
    }

    fn col(&self) -> mongodb::Collection<Document> {
        collection(&self.db_name, &self.col_name)
    }
}

// ---------------------------------------------------------------------------
// Core CRUD
// ---------------------------------------------------------------------------

impl UserService {
    /// Create a new user.
    ///
    /// ID is `MD5("{email}-{phone}")` (Python-compatible).
    /// Password is hashed with bcrypt (cost 10).
    /// Returns the sanitized user document.
    pub async fn add(&self, dto: CreateUserDto) -> BeResult<Value> {
        let id = get_md5(&format!(
            "{}-{}",
            dto.email.as_deref().unwrap_or(""),
            dto.phone
        ));

        // Duplicate check
        if self
            .col()
            .find_one(doc! { "_id": &id })
            .await
            .map_err(|e| BeError::internal_msg(format!("MongoDB: {e}")))?
            .is_some()
        {
            return Err(BeError::validation(
                "User with this email and phone already exists",
            ));
        }

        let now = bson::DateTime::now();
        let mut doc = bson::to_document(&dto)
            .map_err(|e| BeError::internal_msg(format!("BSON serialize: {e}")))?;

        doc.insert("_id", id.clone());
        doc.insert("createdAt", now);
        doc.insert("updatedAt", now);

        // Hash password
        if let Some(pw) = doc.get("password").and_then(|v| v.as_str()).map(str::to_string) {
            doc.insert("password", hash_password(&pw)?);
        }

        // Default status
        doc.entry("status".to_string())
            .or_insert_with(|| Bson::String("active".to_string()));

        self.col()
            .insert_one(doc)
            .await
            .map_err(|e| BeError::internal_msg(format!("Insert failed: {e}")))?;

        info!("User created: {id}");
        self.get_by_id(&id).await
    }

    /// Get a single user by `_id`.  Returns sanitized (no password) document.
    pub async fn get_by_id(&self, id: &str) -> BeResult<Value> {        
//         println!(
//     "Get user by ID: {}, db: {}, collection: {}",
//     id, self.db_name, self.col_name
// );
        let doc = self
            .col()
            .find_one(doc! { "_id": id })
            .await
            .map_err(|e| BeError::internal_msg(format!("MongoDB: {e}")))?
            .ok_or_else(|| BeError::resource_not_found("User", id))?;

        Ok(sanitize_user(doc))
    }

    /// Get a single user by `username`.
    pub async fn get_by_username(&self, username: &str) -> BeResult<Value> {
        let doc = self
            .col()
            .find_one(doc! { "username": username })
            .await
            .map_err(|e| BeError::internal_msg(format!("MongoDB: {e}")))?
            .ok_or_else(|| BeError::resource_not_found("User", username))?;

        Ok(sanitize_user(doc))
    }

    /// Update user.  Only fields present in `dto.data` are written.
    pub async fn update(&self, dto: UpdateUserDto) -> BeResult<Value> {
        // Verify user exists
        let _ = self
            .col()
            .find_one(doc! { "_id": &dto.id })
            .await
            .map_err(|e| BeError::internal_msg(format!("MongoDB: {e}")))?
            .ok_or_else(|| BeError::resource_not_found("User", &dto.id))?;

        let mut set_doc = bson::to_document(&dto.data)
            .map_err(|e| BeError::internal_msg(format!("BSON serialize: {e}")))?;

        // Hash password if provided
        if let Some(pw) = set_doc
            .get("password")
            .and_then(|v| v.as_str())
            .map(str::to_string)
        {
            if !pw.is_empty() {
                set_doc.insert("password", hash_password(&pw)?);
            } else {
                set_doc.remove("password");
            }
        }

        // Email uniqueness check
        if let Some(new_email) = set_doc.get("email").and_then(|v| v.as_str()).map(str::to_string) {
            let conflict = self
                .col()
                .find_one(doc! { "email": &new_email, "_id": { "$ne": &dto.id } })
                .await
                .map_err(|e| BeError::internal_msg(format!("MongoDB: {e}")))?;
            if conflict.is_some() {
                return Err(BeError::validation("Email already in use by another user"));
            }
        }

        set_doc.insert("updatedAt", bson::DateTime::now());

        self.col()
            .update_one(doc! { "_id": &dto.id }, doc! { "$set": set_doc })
            .await
            .map_err(|e| BeError::internal_msg(format!("Update failed: {e}")))?;

        self.get_by_id(&dto.id).await
    }

    /// Update profile — same as `update`, called from the user's own endpoint.
    pub async fn update_profile(&self, dto: UpdateUserDto) -> BeResult<Value> {
        self.update(dto).await
    }

    /// Soft-delete a user (sets `status = "deleted"`).
    pub async fn delete(&self, id: &str) -> BeResult<()> {
        let result = self
            .col()
            .update_one(
                doc! { "_id": id },
                doc! { "$set": { "status": "deleted", "updatedAt": bson::DateTime::now() } },
            )
            .await
            .map_err(|e| BeError::internal_msg(format!("Delete failed: {e}")))?;

        if result.matched_count == 0 {
            return Err(BeError::resource_not_found("User", id));
        }

        info!("User soft-deleted: {id}");
        Ok(())
    }

    /// Paginated user list.
    ///
    /// Returns `(items, total_count)` so the handler can build pagination metadata.
    pub async fn get_all(&self, dto: &FindUserDto) -> BeResult<(Vec<Value>, i64)> {
        let query = build_query(dto);
        let sort_dir = dto.find.base.sort_direction();
        let order_by = dto.find.base.order_by.clone();

        let total = self
            .col()
            .count_documents(query.clone())
            .await
            .map_err(|e| BeError::internal_msg(format!("Count failed: {e}")))? as i64;

        let options = FindOptions::builder()
            .sort(doc! { &order_by: sort_dir })
            .skip(dto.find.base.skip() as u64)
            .limit(dto.find.base.size)
            .build();

        let mut cursor = self
            .col()
            .find(query)
            .with_options(options)
            .await
            .map_err(|e| BeError::internal_msg(format!("Find failed: {e}")))?;

        let mut docs = Vec::new();
        loop {
            match cursor.advance().await {
                Ok(true) => match cursor.deserialize_current() {
                    Ok(doc) => docs.push(sanitize_user(doc)),
                    Err(e) => {
                        return Err(BeError::internal_msg(format!("Cursor deserialize: {e}")))
                    }
                },
                Ok(false) => break,
                Err(e) => return Err(BeError::internal_msg(format!("Cursor advance: {e}"))),
            }
        }

        Ok((docs, total))
    }

    /// Check whether a field value is unique among non-deleted users.
    ///
    /// Returns `true` if the value does NOT exist (is unique).
    pub async fn check_unique(&self, field: &str, value: &str) -> BeResult<bool> {
        let count = self
            .col()
            .count_documents(doc! { field: value, "status": { "$ne": "deleted" } })
            .await
            .map_err(|e| BeError::internal_msg(format!("Count failed: {e}")))?;

        Ok(count == 0)
    }
}

// ---------------------------------------------------------------------------
// Password operations
// ---------------------------------------------------------------------------

impl UserService {
    /// Admin resets a user's password.
    pub async fn reset_password(&self, dto: &ResetPasswordDto) -> BeResult<()> {
        let hashed = hash_password(&dto.password)?;

        let result = self
            .col()
            .update_one(
                doc! { "_id": &dto.id },
                doc! { "$set": { "password": hashed, "updatedAt": bson::DateTime::now() } },
            )
            .await
            .map_err(|e| BeError::internal_msg(format!("Update failed: {e}")))?;

        if result.matched_count == 0 {
            return Err(BeError::resource_not_found("User", &dto.id));
        }

        Ok(())
    }

    /// Authenticated user changes their own password.
    pub async fn change_password(&self, dto: &ChangePasswordDto) -> BeResult<()> {
        let doc = self
            .col()
            .find_one(doc! { "_id": &dto.id })
            .await
            .map_err(|e| BeError::internal_msg(format!("MongoDB: {e}")))?
            .ok_or_else(|| BeError::resource_not_found("User", &dto.id))?;

        let current_hash = doc
            .get_str("password")
            .map_err(|_| BeError::validation("User has no password set"))?;

        if !verify_password(&dto.old_password, current_hash)? {
            return Err(BeError::authentication("Old password is incorrect"));
        }

        let new_hash = hash_password(&dto.new_password)?;

        self.col()
            .update_one(
                doc! { "_id": &dto.id },
                doc! { "$set": { "password": new_hash, "updatedAt": bson::DateTime::now() } },
            )
            .await
            .map_err(|e| BeError::internal_msg(format!("Update failed: {e}")))?;

        Ok(())
    }
}

// ---------------------------------------------------------------------------
// Query builder
// ---------------------------------------------------------------------------

fn build_query(dto: &FindUserDto) -> Document {
    let mut query = doc! { "status": { "$ne": "deleted" } };

    if let Some(ref dashboard_id) = dto.dashboard_id {
        query.insert("dashboardId", dashboard_id.as_str());
    }
    if let Some(ref ws_id) = dto.find.workspace_id {
        query.insert("workspaceId", ws_id.as_str());
    }
    if let Some(ref org_id) = dto.find.organization_id {
        query.insert("organizationId", org_id.as_str());
    }

    // Text search (regex across specified fields)
    if let (Some(ref search), false) = (
        &dto.find.base.search,
        dto.find.base.search_by.is_empty(),
    ) {
        if !search.is_empty() {
            let pattern = if dto.find.base.search_ignore_special {
                search.clone()
            } else {
                escape_regex(search)
            };
            let fields = &dto.find.base.search_by;
            if fields.len() == 1 {
                query.insert(
                    &fields[0],
                    doc! { "$regex": &pattern, "$options": "i" },
                );
            } else {
                let or: Vec<Bson> = fields
                    .iter()
                    .map(|f| {
                        Bson::Document(
                            doc! { f: { "$regex": &pattern, "$options": "i" } },
                        )
                    })
                    .collect();
                query.insert("$or", or);
            }
        }
    }

    // Arbitrary extra filters
    for filter in &dto.find.filters {
        let op = filter.operator.as_deref().unwrap_or("eq");
        if let Ok(bval) = bson::to_bson(&filter.value) {
            match op {
                "ne" => { query.insert(&filter.field, doc! { "$ne": bval }); }
                "gt" => { query.insert(&filter.field, doc! { "$gt": bval }); }
                "lt" => { query.insert(&filter.field, doc! { "$lt": bval }); }
                "gte" => { query.insert(&filter.field, doc! { "$gte": bval }); }
                "lte" => { query.insert(&filter.field, doc! { "$lte": bval }); }
                "regex" | "like" => {
                    if let Some(s) = filter.value.as_str() {
                        query.insert(&filter.field, doc! { "$regex": s, "$options": "i" });
                    }
                }
                "in" => {
                    if let Some(arr) = filter.value.as_array() {
                        let bsons: Vec<Bson> = arr
                            .iter()
                            .filter_map(|v| bson::to_bson(v).ok())
                            .collect();
                        query.insert(&filter.field, doc! { "$in": bsons });
                    }
                }
                _ => { query.insert(&filter.field, bval); }
            }
        }
    }

    query
}

// ---------------------------------------------------------------------------
// Document helpers
// ---------------------------------------------------------------------------

/// Convert a BSON document to a `serde_json::Value` suitable for API responses:
/// - removes `password`
/// - masks `email`
/// - normalises BSON-extended-JSON datetime objects to ISO 8601 strings
pub fn sanitize_user(doc: Document) -> Value {
    let bson_val = Bson::Document(doc);
    let mut json = normalize_bson(
        serde_json::to_value(&bson_val).unwrap_or(Value::Null),
    );

    if let Some(obj) = json.as_object_mut() {
        obj.remove("password");
        if let Some(raw_email) = obj.get("email").and_then(|v| v.as_str()).map(str::to_string) {
            obj.insert("email".to_string(), Value::String(censor_email(&raw_email)));
        }
    }
    json
}

/// Recursively normalise BSON Extended JSON types in a `serde_json::Value`.
///
/// `{"$date":{"$numberLong":"N"}}` → ISO 8601 string
/// `{"$date":"ISO"}` → ISO 8601 string (pass-through)
fn normalize_bson(val: Value) -> Value {
    match val {
        Value::Object(map) => {
            if let Some(date_val) = map.get("$date") {
                return match date_val {
                    Value::String(s) => Value::String(s.clone()),
                    Value::Object(inner) => {
                        if let Some(ms_str) = inner.get("$numberLong").and_then(|v| v.as_str()) {
                            if let Ok(ms) = ms_str.parse::<i64>() {
                                let iso = Utc
                                    .timestamp_millis_opt(ms)
                                    .single()
                                    .map(|dt| dt.to_rfc3339())
                                    .unwrap_or_default();
                                return Value::String(iso);
                            }
                        }
                        Value::Object(
                            inner
                                .iter()
                                .map(|(k, v)| (k.clone(), normalize_bson(v.clone())))
                                .collect(),
                        )
                    }
                    _ => Value::Object(
                        map.into_iter()
                            .map(|(k, v)| (k, normalize_bson(v)))
                            .collect(),
                    ),
                };
            }
            Value::Object(map.into_iter().map(|(k, v)| (k, normalize_bson(v))).collect())
        }
        Value::Array(arr) => Value::Array(arr.into_iter().map(normalize_bson).collect()),
        other => other,
    }
}

/// Mask an email address for privacy: `john@example.com` → `j***@example.com`.
fn censor_email(email: &str) -> String {
    match email.find('@') {
        Some(at) if at > 0 => {
            let first_char = &email[..email
                .char_indices()
                .nth(1)
                .map(|(i, _)| i)
                .unwrap_or(at)];
            format!("{}***{}", first_char, &email[at..])
        }
        _ => email.to_string(),
    }
}

/// Escape special regex metacharacters in a search string.
fn escape_regex(s: &str) -> String {
    const SPECIALS: &[char] = &[
        '\\', '.', '+', '*', '?', '[', '^', ']', '$', '(', ')', '{', '}', '=', '!', '<', '>',
        '|', ':', '-', '#',
    ];
    let mut out = String::with_capacity(s.len() + 4);
    for ch in s.chars() {
        if SPECIALS.contains(&ch) {
            out.push('\\');
        }
        out.push(ch);
    }
    out
}

// ---------------------------------------------------------------------------
// Pagination helper
// ---------------------------------------------------------------------------

/// Build pagination metadata from total count and the requested page/size.
pub fn make_pagination(size: i64, total: i64) -> Pagination {
    Pagination::from_count(size, total)
}
