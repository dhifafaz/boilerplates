use sqlx::postgres::PgPoolOptions;
use sqlx::PgPool;
use tracing::info;

use be_core::BeError;

/// Create a PostgreSQL connection pool from a URL.
pub async fn create_pg_pool(url: &str, max_connections: u32) -> Result<PgPool, BeError> {
    let pool = PgPoolOptions::new()
        .max_connections(max_connections)
        .connect(url)
        .await
        .map_err(BeError::internal)?;

    info!("PostgreSQL pool created (max_conn={max_connections})");
    Ok(pool)
}
