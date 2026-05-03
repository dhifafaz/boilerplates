# Command: /dockerize

Generates or refines deployment artifacts (Dockerfile / docker-compose).

## Trigger
`/dockerize` or `/dockerize [service_name]`

## Execution Steps
1. `<thinking>` Analyze the target service framework (Rust binary, Python Uvicorn/Gunicorn, Next.js standalone).
2. Construct a multi-stage `Dockerfile`.
   - Stage 1: Dependency fetching and compilation (Builder).
   - Stage 2: Minimal runtime image (e.g., Alpine or distroless).
3. Add the new service to `docker-compose.yml`, configuring networks and volume mounts as needed.

## Output Format
Output the contents of the `Dockerfile` and the exact snippet to insert into `docker-compose.yml`. Ensure security best practices (do not run containers as `root`).
