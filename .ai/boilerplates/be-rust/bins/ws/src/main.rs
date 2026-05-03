use tracing::info;
use tracing_subscriber::{layer::SubscriberExt, util::SubscriberInitExt};

#[tokio::main]
async fn main() {
    tracing_subscriber::registry()
        .with(tracing_subscriber::EnvFilter::try_from_default_env().unwrap_or_else(|_| {
            "be_ws=debug".into()
        }))
        .with(tracing_subscriber::fmt::layer())
        .init();

    info!("be WebSocket server starting");

    // WebSocket server will be implemented in Phase 5.
    // Will use Axum's WebSocket support with the same AppState pattern.
    info!("WebSocket server — stub, not yet implemented");
}
