use md5::{Digest, Md5};

/// Compute the MD5 hex digest of the given string.
///
/// Equivalent to Python's `hashlib.md5(string.encode("utf-8")).hexdigest()`.
pub fn get_md5(input: &str) -> String {
    let mut hasher = Md5::new();
    hasher.update(input.as_bytes());
    format!("{:x}", hasher.finalize())
}

/// Build a document `_id` from a serializable value.
///
/// Mirrors the Python `id_builder` function:
/// - If the data already contains an `"id"` field, returns it.
/// - Otherwise, computes `MD5(json.dumps(data))`.
///
/// **Critical constraint (ADR-009):** During parallel operation both Python
/// and Rust must produce byte-identical IDs for the same input. The caller
/// must ensure `serde_json::to_string` output matches Python's `json.dumps`.
pub fn id_from_json(value: &serde_json::Value) -> String {
    if let Some(id) = value.get("id").and_then(|v| v.as_str()) {
        return id.to_string();
    }
    let json_str = serde_json::to_string(value).unwrap_or_default();
    get_md5(&json_str)
}

/// Build an `_id` from a raw JSON string (pre-serialized).
pub fn id_from_str(json_str: &str) -> String {
    get_md5(json_str)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_get_md5() {
        // Python: hashlib.md5(b"hello").hexdigest() == "5d41402abc4b2a76b9719d911017c592"
        assert_eq!(get_md5("hello"), "5d41402abc4b2a76b9719d911017c592");
    }

    #[test]
    fn test_get_md5_empty() {
        // Python: hashlib.md5(b"").hexdigest() == "d41d8cd98f00b204e9800998ecf8427e"
        assert_eq!(get_md5(""), "d41d8cd98f00b204e9800998ecf8427e");
    }

    #[test]
    fn test_id_from_json_with_existing_id() {
        let val = serde_json::json!({"id": "existing-123", "name": "test"});
        assert_eq!(id_from_json(&val), "existing-123");
    }

    #[test]
    fn test_id_from_json_generates_md5() {
        let val = serde_json::json!({"name": "test"});
        let id = id_from_json(&val);
        // Should be MD5 of the JSON serialization
        assert_eq!(id.len(), 32); // MD5 hex is 32 chars
        assert!(id.chars().all(|c| c.is_ascii_hexdigit()));
    }
}
