use serde::Serialize;

/// Pagination metadata for list responses.
///
/// Mirrors the Python `Pagination` model exactly, preserving field names
/// so JSON output is identical between Python and Rust services.
#[derive(Debug, Clone, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct Pagination {
    pub size: i64,
    pub total_elements: i64,
    pub total_pages: i64,
    pub scroll_id: String,
}

impl Default for Pagination {
    fn default() -> Self {
        Self {
            size: 0,
            total_elements: 0,
            total_pages: 0,
            scroll_id: String::new(),
        }
    }
}

impl Pagination {
    /// Compute total pages from size and total document count.
    ///
    /// Equivalent to Python's `Pagination.count_total_pages(size, count)`.
    pub fn from_count(size: i64, count: i64) -> Self {
        let total_pages = if count > 0 && size > 0 {
            (count as f64 / size as f64).ceil() as i64
        } else {
            0
        };

        Self {
            size,
            total_elements: count,
            total_pages,
            scroll_id: String::new(),
        }
    }

    /// Set the Elasticsearch scroll ID for cursor-based pagination.
    pub fn with_scroll_id(mut self, scroll_id: impl Into<String>) -> Self {
        self.scroll_id = scroll_id.into();
        self
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_from_count_basic() {
        let p = Pagination::from_count(10, 95);
        assert_eq!(p.size, 10);
        assert_eq!(p.total_elements, 95);
        assert_eq!(p.total_pages, 10);
    }

    #[test]
    fn test_from_count_exact_division() {
        let p = Pagination::from_count(10, 100);
        assert_eq!(p.total_pages, 10);
    }

    #[test]
    fn test_from_count_zero() {
        let p = Pagination::from_count(10, 0);
        assert_eq!(p.total_pages, 0);
        assert_eq!(p.total_elements, 0);
    }

    #[test]
    fn test_from_count_zero_size() {
        let p = Pagination::from_count(0, 100);
        assert_eq!(p.total_pages, 0);
    }

    #[test]
    fn test_default() {
        let p = Pagination::default();
        assert_eq!(p.size, 0);
        assert_eq!(p.total_elements, 0);
        assert_eq!(p.total_pages, 0);
        assert!(p.scroll_id.is_empty());
    }
}
