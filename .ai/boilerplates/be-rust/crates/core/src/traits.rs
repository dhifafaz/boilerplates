use std::future::Future;

use crate::error::BeResult;
use crate::pagination::Pagination;

/// Generic repository trait for MongoDB CRUD operations.
///
/// Maps to the pattern used in Python's `BaseMongoRepository` + per-service
/// classes. Each concrete implementation targets a specific collection.
pub trait Repository: Send + Sync {
    /// The domain entity type (deserialized from MongoDB documents).
    type Entity: Send + Sync;
    /// The DTO used for creating a new entity.
    type CreateDto: Send + Sync;
    /// The DTO used for updating an existing entity.
    type UpdateDto: Send + Sync;
    /// The DTO used for querying / listing entities.
    type FindDto: Send + Sync;

    fn get_by_id(
        &self,
        id: &str,
    ) -> impl Future<Output = BeResult<Option<Self::Entity>>> + Send;

    fn get_all(
        &self,
        dto: &Self::FindDto,
    ) -> impl Future<Output = BeResult<(Vec<Self::Entity>, i64)>> + Send;

    fn create(
        &self,
        dto: &Self::CreateDto,
    ) -> impl Future<Output = BeResult<Self::Entity>> + Send;

    fn update(
        &self,
        id: &str,
        dto: &Self::UpdateDto,
    ) -> impl Future<Output = BeResult<Self::Entity>> + Send;

    fn delete(&self, id: &str) -> impl Future<Output = BeResult<String>> + Send;
}

/// Service-layer trait wrapping repository operations with business logic.
///
/// Provides a standard interface that Axum handlers call. Implementations
/// can add pre/post processing (validation, related-data lookup, caching)
/// around the underlying `Repository` calls.
pub trait CrudService: Send + Sync {
    type Entity: Send + Sync;
    type CreateDto: Send + Sync;
    type UpdateDto: Send + Sync;
    type FindDto: Send + Sync;

    fn get_by_id(
        &self,
        id: &str,
    ) -> impl Future<Output = BeResult<Self::Entity>> + Send;

    fn get_all(
        &self,
        dto: &Self::FindDto,
    ) -> impl Future<Output = BeResult<(Vec<Self::Entity>, Pagination)>> + Send;

    fn add(
        &self,
        dto: &Self::CreateDto,
    ) -> impl Future<Output = BeResult<Self::Entity>> + Send;

    fn update(
        &self,
        id: &str,
        dto: &Self::UpdateDto,
    ) -> impl Future<Output = BeResult<Self::Entity>> + Send;

    fn delete(&self, id: &str) -> impl Future<Output = BeResult<String>> + Send;
}
