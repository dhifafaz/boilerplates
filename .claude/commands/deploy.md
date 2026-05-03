# /deploy — Deployment Workflow

Guide through deploying vibe-fs services to the target environment.

## Usage

```
/deploy
/deploy backend staging
/deploy web production
/deploy all staging
```

## Pre-Deploy Checklist

Before deploying any service, confirm:

- [ ] All CI checks pass on the target branch
- [ ] Database migrations reviewed and tested
- [ ] Environment variables configured in target environment
- [ ] Dependencies updated and locked (`Cargo.lock` / `poetry.lock` / `package-lock.json`)
- [ ] `CHANGELOG.md` updated
- [ ] Feature flags enabled/disabled as intended

## Backend Deploy (Rust / Python)

```bash
# -- If Rust --
cargo build --release
sqlx migrate run --database-url $DATABASE_URL

# -- If Python --
# (Ensure pip/poetry deps are installed inside the Docker image)
# alembic upgrade head

# 1. Build Docker image
docker build -t vibe-fs-backend .
docker push registry/vibe-fs-backend:$VERSION

# 2. Verify health check
curl https://api.vibe-fs.com/health
```

## Web Deploy (React / Next.js)

```bash
# 1. Install & build
npm ci
npm run build

# 2. Upload dist/ or start standalone (Next.js)
# (adjust for Vercel, Docker standalone, S3+CloudFront, Netlify, etc.)
docker build -t vibe-fs-web .
docker push registry/vibe-fs-web:$VERSION

# 3. Verify deployment
curl -I https://vibe-fs.com
```

## Mobile Deploy (Flutter)

```bash
# Android
flutter build appbundle --release
# Upload to Google Play Console

# iOS
flutter build ipa --release
# Upload to App Store Connect via Xcode or xcrun altool
```

## Post-Deploy Verification

After every deploy:

1. **Health check** — `GET /health` returns `200`
2. **Smoke test** — log in, retrieve data, test main feature
3. **Logs** — check for unexpected errors in the first 5 minutes
4. **Metrics** — verify error rate and p95 latency in monitoring dashboard

## Rollback

```bash
# Backend / Web: redeploy previous Docker image tag
docker pull registry/vibe-fs-$SERVICE:$PREVIOUS_VERSION
# restart service

# Database: revert last migration (only if safe)
# sqlx migrate revert --database-url $DATABASE_URL
# alembic downgrade -1
```

## Environments

| Env        | Backend URL                | Branch  |
|------------|----------------------------|---------|
| local      | http://localhost:8080       | any     |
| staging    | https://api-staging.vibe-fs.com | develop |
| production | https://api.vibe-fs.com    | main    |

## Notes

- Never deploy directly to production from a local machine.
- All production deploys go through CI/CD pipeline.
- Migrations run automatically in CI before the new binary/server starts.
- Keep at least 2 previous Docker image tags available for rollback.
