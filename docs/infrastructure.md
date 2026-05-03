# Infrastructure & Deployments

## Docker Configuration
- **Rust (Backend)**: Harus menggunakan skema *Multi-stage Build*.
  - Stage 1: Build source code dengan Rust image.
  - Stage 2: Runtime image menggunakan base yang super ringan (Distroless / Alpine / Scratch) supaya secure dan efisien memory.
- **React (Web)**: Menggunakan Node container untuk build, kemudian dilayani oleh container *Nginx* pada production.

## Home Lab / Proxmox (Local Host)
- Catat mapping port standar internal dan volume mapping yang esensial, dikelola secara terpusat menggunakan `/deploy/docker-compose.yml`.
- (Tambahkan IP / Network konvensi jika Home Lab Anda sifatnya custom).
