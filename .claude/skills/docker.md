---
description: Template Dockerfile, docker-compose, dan .dockerignore untuk stack Rust/Axum, Python/FastAPI, dan React
---

# Skill: Docker Setup

## Decision Matrix

| Stack | Files yang dibuat |
|-------|-------------------|
| Web only | `apps/web/Dockerfile`, `docker-compose.yml` |
| Backend only | `apps/be/Dockerfile`, `docker-compose.yml` |
| Fullstack | Keduanya + `docker-compose.yml` di root |
| + MongoDB | Tambah service `mongodb` di compose |
| + Redis | Tambah service `redis` di compose |

## Dockerfile — React (Nginx)

```dockerfile
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build:prod

FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

## Dockerfile — Python/FastAPI

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8080
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
```

## Dockerfile — Rust/Axum

```dockerfile
FROM rust:1.78-slim AS builder
WORKDIR /app
COPY Cargo.toml Cargo.lock ./
COPY src ./src
RUN cargo build --release

FROM debian:bookworm-slim
WORKDIR /app
COPY --from=builder /app/target/release/server .
EXPOSE 8080
CMD ["./server"]
```

## docker-compose.yml — Fullstack + MongoDB + Redis

```yaml
version: "3.9"

services:
  backend:
    build: ./apps/be
    ports:
      - "8080:8080"
    env_file: .env
    depends_on:
      - mongodb
      - redis
    networks:
      - app-network

  web:
    build: ./apps/web
    ports:
      - "80:80"
    depends_on:
      - backend
    networks:
      - app-network

  mongodb:
    image: mongo:7
    ports:
      - "27017:27017"
    environment:
      MONGO_INITDB_ROOT_USERNAME: ${MONGO_USER}
      MONGO_INITDB_ROOT_PASSWORD: ${MONGO_PASS}
      MONGO_INITDB_DATABASE: ${MONGO_DB}
    volumes:
      - mongo_data:/data/db
      - ./mongo-init.js:/docker-entrypoint-initdb.d/mongo-init.js:ro
    networks:
      - app-network

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    networks:
      - app-network

volumes:
  mongo_data:

networks:
  app-network:
    driver: bridge
```

> Place `mongo-init.js` at project root alongside `docker-compose.yml`. The `:ro` mount ensures it runs once on first container creation. See `skills/database.md` for the init script template.

## Dockerfile — Rust/Axum (Distroless runtime)

For leaner, more secure production images, prefer Distroless over `debian:bookworm-slim`:

```dockerfile
FROM rust:1.78-slim AS builder
WORKDIR /app
COPY Cargo.toml Cargo.lock ./
RUN mkdir src && echo "fn main() {}" > src/main.rs
RUN cargo build --release
RUN rm -r src
COPY src ./src
RUN cargo build --release

FROM gcr.io/distroless/cc-debian12
COPY --from=builder /app/target/release/server /app
EXPOSE 8080
CMD ["/app"]
```

## nginx.conf

```nginx
server {
    listen 80;
    root /usr/share/nginx/html;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api/ {
        proxy_pass http://backend:8080/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## .dockerignore

```
node_modules
dist
.env
.env.*
target
*.log
.git
README.md
```
