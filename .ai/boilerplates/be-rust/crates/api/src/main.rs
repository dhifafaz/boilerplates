use std::net::SocketAddr;

use tower_http::cors::{Any, CorsLayer};
use tower_http::trace::TraceLayer;
use tracing::info;
use tracing_subscriber::{layer::SubscriberExt, util::SubscriberInitExt};

mod routes;
mod state;

use state::AppState;

#[tokio::main]
async fn main() {
    // Parse command line arguments
    let mut port: u16 = 8000;
    let args: Vec<String> = std::env::args().collect();

    let mut i = 1;
    while i < args.len() {
        match args[i].as_str() {
            "--port" | "-p" => {
                if i + 1 < args.len() {
                    port = args[i + 1].parse().unwrap_or(8000);
                    i += 2;
                } else {
                    eprintln!("Error: --port requires a value");
                    std::process::exit(1);
                }
            }
            "--help" | "-h" => {
                println!("Usage: be-api [OPTIONS]");
                println!("Options:");
                println!("  --port, -p <PORT>  Port number (default: 8000)");
                println!("  --help, -h          Show this help message");
                std::process::exit(0);
            }
            _ => {
                eprintln!("Unknown argument: {}", args[i]);
                std::process::exit(1);
            }
        }
    }

    // Structured logging
    tracing_subscriber::registry()
        .with(tracing_subscriber::EnvFilter::try_from_default_env().unwrap_or_else(|_| {
            "be_api=debug,be_core=debug,tower_http=debug".into()
        }))
        .with(tracing_subscriber::fmt::layer())
        .init();

    // ----------------------------------------------------`---------------------
    // MODE 1 — Dev/scaffold (tidak butuh .env, MongoDB, atau Redis)
    //          Aktif sekarang. Uncomment MODE 2 dan comment baris ini jika
    //          .env + database sudah siap.
    // -------------------------------------------------------------------------
    // let state = AppState::dev_mode();

    // -------------------------------------------------------------------------
    // MODE 2 — Production (butuh .env di be-rs/ dan MongoDB + Redis aktif)
    // -------------------------------------------------------------------------
    use be_config::AppConfig;
    use be_db::{init_mongo, init_redis};
    
    let config = AppConfig::from_env().expect("Failed to load configuration");
    init_mongo(&config).await.expect("Failed to connect to MongoDB");
    init_redis(&config.redis).await.expect("Failed to connect to Redis");
    let state = AppState::new(config);

    // Build router dengan middleware
    let app = routes::build_router()
        .layer(TraceLayer::new_for_http())
        .layer(
            CorsLayer::new()
                .allow_origin(Any)
                .allow_methods(Any)
                .allow_headers(Any),
        )
        .with_state(state);

    let addr = SocketAddr::from(([0, 0, 0, 0], port));
    info!("be API listening on http://{addr}");
    info!("Swagger UI : http://{addr}/swagger-ui");
    info!("OpenAPI JSON: http://{addr}/api-docs/openapi.json");

    let listener = tokio::net::TcpListener::bind(addr)
        .await
        .expect("Failed to bind address");

    axum::serve(listener, app)
        .await
        .expect("Server error");
}
