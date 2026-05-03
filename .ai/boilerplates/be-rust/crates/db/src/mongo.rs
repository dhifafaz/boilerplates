use mongodb::{Client, Collection, Database};
use std::sync::OnceLock;
use tracing::info;

use be_config::AppConfig;
use be_core::BeError;

/// Global singleton for the primary MongoDB client.
static MONGO_CLIENT: OnceLock<Client> = OnceLock::new();
/// Global singleton for the optional "main" MongoDB client.
static MAIN_MONGO_CLIENT: OnceLock<Option<Client>> = OnceLock::new();

/// Initialize the MongoDB client(s) from configuration.
///
/// Must be called once at startup. Subsequent calls are no-ops.
pub async fn init_mongo(config: &AppConfig) -> Result<(), BeError> {
    if MONGO_CLIENT.get().is_some() {
        return Ok(());
    }

    let client = Client::with_uri_str(&config.mongo_uri)
        .await
        .map_err(BeError::internal)?;

    info!("MongoDB primary client connected");
    let _ = MONGO_CLIENT.set(client);

    // Initialize main mongo client if configured
    let main_client = if config.use_main_mongo_db {
        if let Some(ref uri) = config.main_mongo_uri {
            let c = Client::with_uri_str(uri)
                .await
                .map_err(BeError::internal)?;
            info!("MongoDB main client connected");
            Some(c)
        } else {
            None
        }
    } else {
        None
    };
    let _ = MAIN_MONGO_CLIENT.set(main_client);

    Ok(())
}

/// Get a reference to the primary MongoDB client.
pub fn mongo_client() -> &'static Client {
    MONGO_CLIENT
        .get()
        .expect("MongoDB client not initialized — call init_mongo() first")
}

/// Get a reference to the optional main MongoDB client.
pub fn main_mongo_client() -> Option<&'static Client> {
    MAIN_MONGO_CLIENT.get().and_then(|opt| opt.as_ref())
}

/// Get a database handle by name from the primary client.
pub fn database(name: &str) -> Database {
    mongo_client().database(name)
}

/// Get a typed collection handle.
pub fn collection<T: Send + Sync>(db_name: &str, collection_name: &str) -> Collection<T> {
    database(db_name).collection(collection_name)
}
