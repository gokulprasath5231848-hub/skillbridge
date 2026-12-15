# AGENTS.md — CIT SkillBridge Engineering & Security Rules

## 1. Purpose
This document defines mandatory engineering, architecture, security, and workflow rules for all contributors and AI coding agents working on **CIT SkillBridge**. Read this file and all relevant documents in `docs/` before making any code changes.

## 2. Architecture Invariants
- **Modular Monolith:** Backend is a single FastAPI modular monolith (`backend/app/modules/<module>/`). Do NOT split into microservices.
- **Module Boundaries:** Each backend module separates `router.py`, `service.py`, `repository.py`, `schemas.py`, and `models.py` (or domain subpackages). Never place business logic in `main.py` or raw SQL in routers.
- **Database Source of Truth:** PostgreSQL 16+ via SQLAlchemy 2.0 (async/sync as configured) and Alembic migrations. All primary keys are UUIDs; all timestamps are UTC (`TIMESTAMPTZ`).
- **Background Processing:** Use a PostgreSQL-backed job queue (`sync_jobs` / worker loop) with a separate worker process. Do NOT introduce Redis or Celery unless workload metrics justify it.
- **No Arbitrary Code Execution in MVP:** Do NOT build an online code judge or execute untrusted student code in the MVP. Future execution requires gVisor/Firecracker isolation.

## 3. Security-First Rules (OWASP ASVS 5.0.0 Level 2 Baseline)
- **Authentication:** Argon2id password hashing; server-managed sessions stored in PostgreSQL; cookies with `HttpOnly`, `Secure` (in non-local), and `SameSite=Lax` (or `Strict`); session rotation on login/privilege change; short-lived single-use password reset tokens; mandatory MFA for `ADMIN` accounts.
- **Authorization:** Enforce RBAC (`STUDENT`, `ADMIN`; extensible to `MENTOR`, `INSTRUCTOR`) and object-level ownership checks on every student-owned resource. Never trust client-supplied `user_id` or `student_id`. Students cannot escalate roles.
- **API & Input Validation:** Strict Pydantic v2 schemas, parameterized queries only, CSRF protection for cookie-authenticated state-changing endpoints, explicit CORS allowlists, request-size limits, rate limiting on auth/sync/mutation endpoints, and generic error responses in production (no stack traces or secrets).
- **Frontend Security:** Strict CSP, no `dangerouslySetInnerHTML`, safe Markdown rendering (sanitized), no secrets or DB credentials in `VITE_*` variables.
- **UI & Design System:** Follow `docs/design-system.md` strictly (anti-AI rules, `#0F2942` primary, `#D95D24` accent, `Space Grotesk` + `Plus Jakarta Sans` + `JetBrains Mono`, no `Inter`, no glassmorphism/glows/purple-blue gradients/emojis).
- **External Platform Integrations:**
  - Never ask for or store student passwords, session cookies, or personal OAuth tokens for Codeforces, HackerRank, or CodeChef.
  - Never scrape or crawl platforms against their Terms of Service.
  - Allowlist exact external API base URLs (e.g., `https://codeforces.com/api/`) to prevent SSRF; enforce strict timeouts, response-size caps, and concurrency limits.
  - Never merge Codeforces, CodeChef, and HackerRank scores into an artificial combined rating.

## 4. Curriculum & Data Integrity Rules
- **DSA Curriculum DAG:** Prerequisites must form a validated Directed Acyclic Graph (DAG). Reject cycles at service and admin API boundaries.
- **Content Availability States:** Every DSA topic tracks `PLANNED | DRAFT | AVAILABLE | REVIEWED`. Never misrepresent planned/draft topics as completed lessons.
- **Mastery Model:** Never award `MASTERED` from lesson clicks alone. Mastery requires assessment/practice evidence.
- **No Fabricated Data:** Never fabricate platform ratings, submission counts, or placement eligibility rules. Label any development seed/demo data explicitly.

## 5. Development Workflow
1. Work strictly on **one authorized phase/milestone at a time**. Do not jump ahead.
2. Present an implementation plan before significant structural edits.
3. Write automated tests (unit, integration, and cross-student/RBAC authorization tests) alongside every feature.
4. Run backend tests (`pytest`), type/lint checks, and frontend build/tests (`npm run build`, `vitest`) after changes.
5. Update `harness/build-log.md` and relevant `docs/` after each milestone.
6. Never delete unrelated user files, reset Git history, or deploy without explicit approval.
