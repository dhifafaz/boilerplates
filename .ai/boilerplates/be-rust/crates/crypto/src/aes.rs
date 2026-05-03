use aes::cipher::{BlockDecrypt, BlockEncrypt, KeyInit};
use aes::Aes128;
use base64::{engine::general_purpose::STANDARD as BASE64, Engine};

use be_core::BeError;

/// AES-128 ECB encrypt, then Base64 encode.
///
/// Mirrors Python's `encrypt_aes_data`:
/// ```python
/// cipher = AES.new(key.encode(), AES.MODE_ECB)
/// data = data.encode()
/// while len(data) % 16 != 0:
///     data += b' '
/// encrypted = cipher.encrypt(data)
/// return base64.b64encode(encrypted).decode()
/// ```
///
/// Padding: space (0x20) bytes to align to 16-byte blocks.
pub fn encrypt_aes_ecb(key: &str, plaintext: &str) -> Result<String, BeError> {
    let key_bytes = key.as_bytes();
    if key_bytes.len() != 16 {
        return Err(BeError::validation(format!(
            "AES key must be 16 bytes, got {}",
            key_bytes.len()
        )));
    }

    let cipher = Aes128::new_from_slice(key_bytes)
        .map_err(|e| BeError::internal_msg(format!("AES key init failed: {e}")))?;

    // Pad with spaces to 16-byte boundary (matching Python behavior)
    let mut data = plaintext.as_bytes().to_vec();
    while data.len() % 16 != 0 {
        data.push(b' ');
    }

    // Encrypt block-by-block
    for chunk in data.chunks_exact_mut(16) {
        let block = aes::Block::from_mut_slice(chunk);
        cipher.encrypt_block(block);
    }

    Ok(BASE64.encode(&data))
}

/// Base64 decode, then AES-128 ECB decrypt, trimming trailing spaces.
///
/// Mirrors Python's `decrypt_aes_data`.
pub fn decrypt_aes_ecb(key: &str, ciphertext_b64: &str) -> Result<String, BeError> {
    let key_bytes = key.as_bytes();
    if key_bytes.len() != 16 {
        return Err(BeError::validation(format!(
            "AES key must be 16 bytes, got {}",
            key_bytes.len()
        )));
    }

    let cipher = Aes128::new_from_slice(key_bytes)
        .map_err(|e| BeError::internal_msg(format!("AES key init failed: {e}")))?;

    let mut data = BASE64
        .decode(ciphertext_b64)
        .map_err(|e| BeError::Parsing {
            message: format!("Base64 decode failed: {e}"),
            parse_type: Some("base64".to_string()),
            sub_category: None,
            meta: std::collections::HashMap::new(),
        })?;

    if data.len() % 16 != 0 {
        return Err(BeError::validation(
            "Ciphertext length is not a multiple of 16",
        ));
    }

    // Decrypt block-by-block
    for chunk in data.chunks_exact_mut(16) {
        let block = aes::Block::from_mut_slice(chunk);
        cipher.decrypt_block(block);
    }

    // Trim trailing space padding
    let plaintext = String::from_utf8(data)
        .map_err(|e| BeError::internal_msg(format!("UTF-8 decode failed: {e}")))?;

    Ok(plaintext.trim_end().to_string())
}

/// Encrypt arbitrary data by first JSON-serializing it.
///
/// Matches `encrypt_aes_data(data, secret_key)` from Python.
pub fn encrypt_aes_data(
    data: &serde_json::Value,
    secret_key: &str,
) -> Result<String, BeError> {
    let json_str = serde_json::to_string(data)
        .map_err(|e| BeError::internal_msg(format!("JSON serialize failed: {e}")))?;
    encrypt_aes_ecb(secret_key, &json_str)
}

/// Decrypt Base64+AES back to a JSON value.
pub fn decrypt_aes_data(
    ciphertext_b64: &str,
    secret_key: &str,
) -> Result<serde_json::Value, BeError> {
    let json_str = decrypt_aes_ecb(secret_key, ciphertext_b64)?;
    serde_json::from_str(&json_str).map_err(|e| BeError::Parsing {
        message: format!("JSON parse after decryption failed: {e}"),
        parse_type: Some("json".to_string()),
        sub_category: None,
        meta: std::collections::HashMap::new(),
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    const TEST_KEY: &str = "0123456789abcdef"; // 16 bytes

    #[test]
    fn test_encrypt_decrypt_roundtrip() {
        let plaintext = "Hello, be!";
        let encrypted = encrypt_aes_ecb(TEST_KEY, plaintext).unwrap();
        let decrypted = decrypt_aes_ecb(TEST_KEY, &encrypted).unwrap();
        assert_eq!(decrypted, plaintext);
    }

    #[test]
    fn test_encrypt_decrypt_exact_block() {
        // Exactly 16 bytes — no padding needed
        let plaintext = "1234567890123456";
        let encrypted = encrypt_aes_ecb(TEST_KEY, plaintext).unwrap();
        let decrypted = decrypt_aes_ecb(TEST_KEY, &encrypted).unwrap();
        assert_eq!(decrypted, plaintext);
    }

    #[test]
    fn test_encrypt_decrypt_json_data() {
        let data = serde_json::json!({"name": "test", "value": 42});
        let encrypted = encrypt_aes_data(&data, TEST_KEY).unwrap();
        let decrypted = decrypt_aes_data(&encrypted, TEST_KEY).unwrap();
        assert_eq!(decrypted, data);
    }

    #[test]
    fn test_invalid_key_length() {
        let result = encrypt_aes_ecb("short", "data");
        assert!(result.is_err());
    }
}
