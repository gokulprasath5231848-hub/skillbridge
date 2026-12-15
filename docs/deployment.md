# Deployment & Operations — CIT SkillBridge

## 1. Hosting Architecture (Separated Managed Services)

CIT SkillBridge separates its three runtime tiers across managed platforms:

| Tier | Provider | Config File | Purpose |
|---|---|---|---|
| **Database** | **Neon** (Serverless PostgreSQL 16+) | `.env` / Render Env | Primary relational store + `sync_jobs` queue with TLS (`sslmode=require`) and encryption at rest. |
| **Backend & Worker** | **Render** (Python Web Service + Background Worker) | `render.yaml` | FastAPI modular monolith (`cit-skillbridge-api`) and async sync worker (`cit-skillbridge-worker`). |
| **Frontend** | **Netlify** (Static SPA + Edge Headers) | `netlify.toml` | React + Vite production bundle (`frontend/dist`) with CSP, security headers, and SPA routing. |

Local development continues to use `docker-compose.yml` for a self-contained PostgreSQL + FastAPI + Worker + Vite environment.

## 2. Neon Database Configuration
- **Runtime (`DATABASE_URL`):** Use Neon's **pooled** connection string (`-pooler` hostname) with `?sslmode=require` for `cit-skillbridge-api` and `cit-skillbridge-worker`.
- **Migrations (`MIGRATION_DATABASE_URL`):** Use Neon's **direct (unpooled)** connection string with `?sslmode=require` when running `alembic upgrade head` so advisory locks and DDL transactions behave reliably.
- **Least-Privilege Roles:** Create a dedicated runtime role (`skillbridge_app`) with `SELECT, INSERT, UPDATE, DELETE` only, separate from the migration/owner role.
- **Backups & Restore:** Neon provides point-in-time recovery (PITR) / branching; Phase 10 requires verifying a restore into a clean Neon branch.

## 3. Render Backend & Worker Configuration
Defined in [render.yaml](../render.yaml):
- **`cit-skillbridge-api`:**
  - Root directory: `backend`
  - Build: `pip install --upgrade pip && pip install .`
  - Start: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
  - Health check: `/api/v1/health`
- **`cit-skillbridge-worker`:**
  - Root directory: `backend`
  - Start: `python -m app.workers.runner`
- Set `DATABASE_URL`, `MIGRATION_DATABASE_URL`, and `CORS_ALLOWED_ORIGINS` in the Render dashboard (`sync: false` keeps secrets out of Git).

## 4. Netlify Frontend & Cross-Origin Cookie Strategy
Defined in [netlify.toml](../netlify.toml):
- Base directory: `frontend`, build command: `npm run build`, publish directory: `dist`.
- **Recommended Same-Origin Proxy:** Uncomment the `/api/*` redirect in `netlify.toml` pointing to `https://<your-render-service>.onrender.com/api/:splat` (`status = 200`, `force = true`) and set `VITE_API_BASE_URL=/api/v1`. This keeps the SPA and API on the same origin so `HttpOnly; Secure; SameSite=Lax` session cookies work without third-party cookie blocking.
- **Alternative Direct Cross-Origin:** Set `VITE_API_BASE_URL=https://<your-render-service>.onrender.com/api/v1`, set `CORS_ALLOWED_ORIGINS=https://<your-site>.netlify.app` on Render, and configure session cookies with `SameSite=None; Secure`.

## 5. Secrets & CI/CD Rules
- Never commit `.env` files, Neon passwords, or Render keys.
- Never place backend secrets or database URLs in `VITE_*` variables.
- CI/CD pipeline (`.github/workflows/ci.yml`) runs `ruff`, `mypy`, `pytest`, `tsc --noEmit`, `vitest`, `npm run build`, and security scans (`gitleaks`, `bandit`, `semgrep`, `pip-audit`, `npm audit`, `trivy`) before release.
