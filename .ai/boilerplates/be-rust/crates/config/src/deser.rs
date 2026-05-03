/// Serde helpers for deserializing numeric env-var values.
///
/// `#[serde(flatten)]` passes values through serde's `Content::String` rather
/// than envy's type-aware `Val` deserializer, so numeric fields in flattened
/// sub-configs need explicit string-to-number parsing.

use serde::{de, Deserialize, Deserializer};
use std::str::FromStr;

fn from_str_inner<'de, T, D>(d: D) -> Result<T, D::Error>
where
    T: FromStr,
    T::Err: std::fmt::Display,
    D: Deserializer<'de>,
{
    let s = String::deserialize(d)?;
    T::from_str(s.trim()).map_err(de::Error::custom)
}

pub fn u8_from_str<'de, D: Deserializer<'de>>(d: D) -> Result<u8, D::Error> {
    from_str_inner(d)
}

pub fn u16_from_str<'de, D: Deserializer<'de>>(d: D) -> Result<u16, D::Error> {
    from_str_inner(d)
}

pub fn i32_from_str<'de, D: Deserializer<'de>>(d: D) -> Result<i32, D::Error> {
    from_str_inner(d)
}

pub fn i64_from_str<'de, D: Deserializer<'de>>(d: D) -> Result<i64, D::Error> {
    from_str_inner(d)
}

/// Parses `"true"`, `"True"`, `"1"` as `true`; `"false"`, `"False"`, `"0"` as `false`.
pub fn bool_from_str<'de, D: Deserializer<'de>>(d: D) -> Result<bool, D::Error> {
    let s = String::deserialize(d)?;
    match s.trim().to_lowercase().as_str() {
        "true" | "1" | "yes" => Ok(true),
        "false" | "0" | "no" => Ok(false),
        other => Err(de::Error::custom(format!("expected bool, got {:?}", other))),
    }
}

/// For `Option<T>` fields that may be absent or empty.
pub fn opt_u16_from_str<'de, D: Deserializer<'de>>(d: D) -> Result<Option<u16>, D::Error> {
    let s = String::deserialize(d)?;
    let s = s.trim();
    if s.is_empty() {
        return Ok(None);
    }
    u16::from_str(s).map(Some).map_err(de::Error::custom)
}
