# Staging & Pilot Release Guide — CIT SkillBridge

## 1. Pre-Release Checklist (Neon + Render + Netlify)
1. **Neon Database Provisioning:**
   - Create `staging` and `production` Neon projects/branches with TLS (`?sslmode=require`).
   - Run Alembic migrations using the **direct (unpooled)** `MIGRATION_DATABASE_URL`:
     ```bash
     alembic upgrade head
     ```
   - Verify least-privilege runtime role (`skillbridge_app`) has `SELECT, INSERT, UPDATE, DELETE` only.
2. **Backup & Restore Verification Drill:**
   - Create a Neon branch from a point-in-time snapshot (`main` -> `restore-verify-<date>`).
   - Connect read-only, verify row counts across `users`, `dsa_topics`, `dsa_lessons`, `assessments`, and `platform_accounts`, then record the result in `harness/security-review/`.
3. **Render Web & Worker Deployment (`render.yaml`):**
   - Set `APP_ENV=production`, `DEBUG=false`, >=32-byte random `SESSION_SECRET_KEY` and `CSRF_SECRET_KEY`, pooled `DATABASE_URL`, and `CORS_ALLOWED_ORIGINS`.
   - Confirm `/api/v1/health` returns `200 OK` with `"database": "connected"`.
   - Confirm `cit-skillbridge-worker` is running and polling `sync_jobs`.
4. **Netlify Frontend Deployment (`netlify.toml`):**
   - Enable the `/api/*` rewrite to the Render service URL (keeping `HttpOnly` cookies same-origin `SameSite=Lax`) and set `VITE_API_BASE_URL=/api/v1`.
   - Verify CSP, `X-Frame-Options: DENY`, and `X-Content-Type-Options: nosniff` response headers.
5. **Admin Bootstrap & Curriculum Seed:**
   - Promote initial administrator account in DB, enroll TOTP MFA via `POST /api/v1/auth/mfa/enroll`, verify code via `POST /api/v1/auth/mfa/verify`, and trigger `POST /api/v1/admin/dsa/seed` to seed the 15-stage DSA curriculum, 20 C++ lessons, Skill DNA diagnostic, and Career Tracks.
6. **Dynamic Security Scan (OWASP ZAP Baseline):**
   - Run `zaproxy/action-baseline` against the staging Netlify/Render URL before opening to CIT pilot students; zero Critical/High findings required.
