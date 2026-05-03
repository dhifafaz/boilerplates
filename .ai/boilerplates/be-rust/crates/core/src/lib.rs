pub mod error;
pub mod id;
pub mod pagination;
pub mod response;
pub mod traits;

// Re-export the most commonly used types at crate root for ergonomics.
pub use error::{ErrorCategory, ErrorSubCategory, BeError, BeResult};
pub use id::{get_md5, id_from_json, id_from_str};
pub use pagination::Pagination;
pub use response::{BaseResponse, BaseResponseFailed, MetadataFailed, MetadataSuccess};
pub use traits::{CrudService, Repository};
