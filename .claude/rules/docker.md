# Docker Standard

Lihat `commands/init-project.md` untuk workflow lengkap generate Docker saat CREATE mode.

---

## Core Rules

- `docker-compose.yml` SELALU di root project — tidak pernah di dalam `/frontend/` atau `/backend/`
- Satu project = satu `docker-compose.yml` yang mencakup seluruh stack (FE + BE + DB)
- Jangan hardcode secrets — gunakan `env_file: .env` atau `${VAR}`
- Jangan gunakan tag `latest` — pin ke versi spesifik
- Docker di-generate FRESH per project saat CREATE mode (tidak di-copy dari template)
- `mongo-init.js` ditempatkan di root project dan di-mount ke `/docker-entrypoint-initdb.d/` — jangan hardcode credentials di dalamnya, gunakan `process.env.*`

---

## Rust Backend — Multi-Stage Build

WAJIB gunakan multi-stage build untuk semua Rust backend:

```dockerfile
# Stage 1: Build
FROM rust:1-slim AS builder
WORKDIR /app
COPY . .
RUN cargo build --release

# Stage 2: Runtime — image minimal, secure, efisien memory
FROM gcr.io/distroless/cc-debian12
COPY --from=builder /app/target/release/app /app
EXPOSE 8080
CMD ["/app"]
```

Rules:
- Stage 2 runtime: Distroless / Alpine / Scratch — pilih yang paling ringan
- Jangan jalankan production dengan full Rust builder image
- Jangan include source code atau build artifacts di runtime stage

---

## React Frontend — Node Build + Nginx Serve

```dockerfile
# Stage 1: Build
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build:prod

# Stage 2: Serve
FROM nginx:1.27-alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
```

Rules:
- Jangan expose Node/Vite dev server ke production
- Sertakan `nginx.conf` yang dikonfigurasi untuk SPA routing (fallback ke `index.html`)

---

## docker-compose.yml Template

```yaml
services:
  frontend:
    build:
      context: ./frontend
    ports:
      - "80:80"
    depends_on:
      - backend

  backend:
    build:
      context: ./backend
    ports:
      - "8080:8080"
    env_file: .env
    depends_on:
      - db
      - redis

  db:
    image: mongo:7
    ports:
      - "27017:27017"
    volumes:
      - mongo_data:/data/db

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

volumes:
  mongo_data:
```

---

## Port Mapping Standar

| Service | Port |
|---------|------|
| Backend (Rust/FastAPI) | 8080 |
| Frontend (Nginx) | 80 |
| MongoDB | 27017 |
| Redis | 6379 |

---

## Volume & Network

- Gunakan named volumes untuk persistent data (MongoDB, Redis)
- Definisikan custom network jika isolasi antar service diperlukan
- Kelola secara terpusat via `deploy/docker-compose.yml`
