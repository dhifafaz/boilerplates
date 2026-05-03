# BE-Rust

A Rust-based backend project with a modular architecture using Cargo workspaces.

## Project Structure

This is a Cargo workspace containing multiple crates and binaries:

### Crates (`crates/`)
- `be-core`: Core utilities and common types
- `be-config`: Configuration management
- `be-auth`: Authentication and authorization logic
- `be-crypto`: Cryptographic operations
- `be-db`: Database connections (MongoDB, Redis, PostgreSQL, MySQL)
- `be-messaging`: Message queue integrations (Kafka, RabbitMQ)
- `be-storage`: Storage integrations (S3, etc.)
- `be-middleware`: HTTP middleware components
- `be-dto`: Data Transfer Objects
- `be-service`: Business logic services
- `be-api`: Main API server using Axum

### Binaries (`bins/`)
- `be-worker`: Background worker processes
- `be-ws`: WebSocket server

## Prerequisites

- Rust 1.70 or later
- Cargo (ships with Rust)
- A running MongoDB and Redis instance (for production mode)
- `.env` file at the workspace root (see [Configuration](#configuration))

## Installing Rust

### Linux / macOS

Install via [rustup](https://rustup.rs/):

```bash
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

Reload your shell, then verify:

```bash
rustc --version
cargo --version
```

### Windows

Download and run the installer from [https://rustup.rs/](https://rustup.rs/) (`rustup-init.exe`), or install via winget:

```powershell
winget install Rustlang.Rustup
```

After installation, open a new terminal and verify:

```powershell
rustc --version
cargo --version
```

### Updating Rust

```bash
rustup update stable
```

## Building

Build all crates in the workspace:

```bash
cargo build
```

Release mode:

```bash
cargo build --release
```

## Running

All binaries are run by package name using `cargo run -p <package>`. Anything after `--` is passed to the binary itself.

### API Server (`be-api`)

Run on a specific port:

```bash
cargo run -p be-api -- -p {port}
```

Example — start on port `8080`:

```bash
cargo run -p be-api -- -p 8080
```

If `-p` is omitted, the server defaults to port `8000`.

Available flags:

| Flag | Alias | Description |
|------|-------|-------------|
| `--port <PORT>` | `-p` | Port number (default: `8000`) |
| `--help` | `-h` | Show help |

Once running:
- API: `http://localhost:{port}`
- Swagger UI: `http://localhost:{port}/swagger-ui`
- OpenAPI JSON: `http://localhost:{port}/api-docs/openapi.json`

### Worker (`be-worker`)

```bash
cargo run -p be-worker
```

### WebSocket Server (`be-ws`)

```bash
cargo run -p be-ws
```

### Release Binaries

After `cargo build --release`, binaries are available in `target/release/`:

```bash
./target/release/be-api -p 8080
./target/release/be-worker
./target/release/be-ws
```

## Testing

Run tests across the whole workspace:

```bash
cargo test
```

Run tests for a single crate:

```bash
cargo test -p be-api
```

## Configuration

Configuration is handled by the `be-config` crate via environment variables and a `.env` file at the workspace root. The API server loads this on startup and connects to MongoDB and Redis before accepting requests.

Example `.env`:

```env
MONGO_URI=mongodb://localhost:27017
MONGO_DB=be_rust
REDIS_URL=redis://localhost:6379
# ... add other variables required by be-config
```

## Dependencies

Key dependencies managed at the workspace level:
- **Async Runtime**: Tokio
- **Web Framework**: Axum with Tower / tower-http
- **Serialization**: Serde, serde_json
- **Databases**: MongoDB, Redis, SQLx (PostgreSQL, MySQL)
- **Messaging**: Kafka (rdkafka), RabbitMQ (lapin)
- **Storage**: AWS S3
- **Auth**: JWT, bcrypt, TOTP
- **Logging**: tracing, tracing-subscriber
- **OpenAPI**: utoipa


## License