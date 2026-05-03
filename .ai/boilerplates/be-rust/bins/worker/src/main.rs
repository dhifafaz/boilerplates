use clap::Parser;
use tracing::info;
use tracing_subscriber::{layer::SubscriberExt, util::SubscriberInitExt};

/// be background worker — runs consumers, schedulers, and batch jobs.
#[derive(Parser, Debug)]
#[command(name = "be-worker", version, about)]
struct Cli {
    /// Worker type to run
    #[arg(short, long)]
    worker: String,
}

#[tokio::main]
async fn main() {
    tracing_subscriber::registry()
        .with(tracing_subscriber::EnvFilter::try_from_default_env().unwrap_or_else(|_| {
            "be_worker=debug".into()
        }))
        .with(tracing_subscriber::fmt::layer())
        .init();

    let cli = Cli::parse();
    info!(worker = %cli.worker, "Starting be worker");

    // Worker dispatch will be implemented in Phase 5.
    // Each worker type (event_consumer, dataset_consumer, cache_worker, etc.)
    // maps to a function that runs the corresponding background loop.
    match cli.worker.as_str() {
        other => {
            tracing::error!(worker = %other, "Unknown worker type");
            std::process::exit(1);
        }
    }
}
