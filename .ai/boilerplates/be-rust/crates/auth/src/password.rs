use be_core::BeError;

/// Hash a password using bcrypt (cost = 10, matching Python's `bcrypt.gensalt(10)`).
pub fn hash_password(password: &str) -> Result<String, BeError> {
    bcrypt::hash(password, 10)
        .map_err(|e| BeError::internal_msg(format!("bcrypt hash failed: {e}")))
}

/// Verify a password against a bcrypt hash.
pub fn verify_password(password: &str, hash: &str) -> Result<bool, BeError> {
    bcrypt::verify(password, hash)
        .map_err(|e| BeError::internal_msg(format!("bcrypt verify failed: {e}")))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_hash_and_verify() {
        let password = "test_password_123";
        let hash = hash_password(password).unwrap();
        assert!(verify_password(password, &hash).unwrap());
        assert!(!verify_password("wrong_password", &hash).unwrap());
    }
}
