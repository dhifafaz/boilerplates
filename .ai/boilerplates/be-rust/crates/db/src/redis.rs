use redis::aio::ConnectionManager;
use std::sync::OnceLock;
use tracing::info;

use be_config::RedisConfig;
use be_core::BeError;

static REDIS_CONN: OnceLock<ConnectionManager> = OnceLock::new();

/// Initialize the async Redis connection manager.
pub async fn init_redis(config: &RedisConfig) -> Result<(), BeError> {
    if REDIS_CONN.get().is_some() {
        return Ok(());
    }

    let url = format!(
        "redis://:{}@{}:{}/{}",
        config.password, config.host, config.port, config.db
    );

    let client = redis::Client::open(url).map_err(BeError::internal)?;
    let manager = ConnectionManager::new(client)
        .await
        .map_err(BeError::internal)?;

    info!("Redis connection manager initialized");
    let _ = REDIS_CONN.set(manager);

    Ok(())
}

/// Get a clone of the async Redis connection manager.
pub fn redis_conn() -> ConnectionManager {
    REDIS_CONN
        .get()
        .expect("Redis not initialized — call init_redis() first")
        .clone()
}
