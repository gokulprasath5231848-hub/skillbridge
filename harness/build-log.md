# CIT SkillBridge — Build Log

## Phase 00 — Planning and Project Definition
- **Date:** 2026-12-15
- **Status:** Completed (Awaiting Review before Phase 01)
- **Workspace Inspection:** Inspected `C:\Users\ADMIN\Documents`. No existing `cit-skillbridge` repository was present; initialized an isolated repository at `C:\Users\ADMIN\Documents\cit-skillbridge` without modifying any existing user files.
- **Created Files:**
  - `.gitignore`
  - `AGENTS.md`
  - `GOALS.md`
  - `PLANS.md`
  - `README.md`
  - `docs/architecture.md`
  - `docs/database-schema.md`
  - `docs/api-contracts.md`
  - `docs/security-policy.md`
  - `docs/deployment.md`
  - `docs/design-system.md`
  - `harness/build-log.md`
- **Next Gate:** Review Phase 00 planning foundation before starting Phase 01 (Project Foundation).

## Phase 01 — Project Foundation
- **Date:** 2026-12-15
- **Status:** Implemented (Awaiting Review before Phase 02)
- **Deliverables Created:**
  - Root: `.env.example`, `docker-compose.yml`, `.github/workflows/ci.yml`
  - Backend: `backend/pyproject.toml`, `backend/Dockerfile`, `backend/alembic.ini`, `backend/alembic/env.py`, `backend/alembic/script.py.mako`, `backend/app/main.py`, `backend/app/core/{config,database,security}.py`, `backend/app/api/v1/router.py` (`/api/v1/health`), `backend/app/workers/runner.py`, `backend/tests/test_health.py`
  - Frontend: `frontend/package.json`, `frontend/Dockerfile`, `frontend/tsconfig.json`, `frontend/vite.config.ts`, `frontend/index.html`, `frontend/src/index.css` (design tokens), `frontend/src/services/api.ts`, `frontend/src/hooks/useTheme.ts`, `frontend/src/layouts/AppShell.tsx`, `frontend/src/pages/FoundationPage.tsx`, `frontend/src/App.tsx`, `frontend/src/App.test.tsx`
- **Verification Results:**
  - `ruff check app tests`: Passed (`All checks passed!`)
  - `npm test` (Vitest): Passed (`1 passed (1)`)
  - `npm run build` (`tsc -b && vite build`): Passed (`dist/` built in 4.56s)
  - Environment notes: Local Windows Application Control policy blocked `.pyd` C-extension DLL loading (`sqlalchemy._util_cy` / `mypy`) in `backend/.venv`, and Docker Desktop daemon (`dockerDesktopLinuxEngine`) was not running, so `pytest`, `mypy`, and live PostgreSQL container startup remain to be run with Docker Desktop started or in CI.
- **Deployment Split Update (Neon + Render + Netlify):**
  - Added [render.yaml](render.yaml) for `cit-skillbridge-api` and `cit-skillbridge-worker`.
  - Added [netlify.toml](netlify.toml) for Netlify SPA build, security headers, and optional same-origin `/api/*` proxy.
  - Updated `.env.example`, `docs/deployment.md`, `backend/app/core/config.py`, and `backend/alembic/env.py` to support Neon pooled `DATABASE_URL` vs direct `MIGRATION_DATABASE_URL`.

## Phase 02 — Authentication and Student Management
- **Date:** 2026-12-15
- **Status:** Implemented (Awaiting Review before Phase 03)
- **Deliverables Created:**
  - Models & Migration: `backend/app/modules/auth/models.py`, `backend/alembic/versions/0001_auth_and_student_profiles.py` (`roles`, `users`, `student_profiles`, `user_sessions`, `password_reset_tokens`, `email_verification_tokens`, `audit_events`).
  - Security & Auth: `backend/app/modules/auth/{security,schemas,service,dependencies,router}.py` (Argon2id, server-managed cookie sessions, CSRF synchronizer, RFC 6238 TOTP Admin MFA, sliding-window rate limiter, password recovery, email verification, audit logging).
  - Student & Admin Routers: `backend/app/modules/students/router.py` (`GET/PATCH /users/me`), `backend/app/modules/admin/router.py` (`PATCH /admin/users/{id}/role`, `GET /admin/audit-events`).
  - Frontend: `frontend/src/services/api.ts`, `frontend/src/hooks/useAuth.ts`, `frontend/src/pages/AuthPages.tsx`, `frontend/src/pages/ProfilePage.tsx`, updated `AppShell.tsx` and `App.tsx`.
  - Tests: `backend/tests/test_auth.py`, `frontend/src/App.test.tsx`.

## Phase 03 — DSA Curriculum Foundation
- **Date:** 2026-12-15
- **Status:** Implemented (Awaiting Review before Phase 04)
- **Deliverables Created:**
  - Models & Migration: `backend/app/modules/dsa/models.py`, `backend/alembic/versions/0002_dsa_curriculum_foundation.py` (`dsa_categories`, `dsa_topics`, `dsa_topic_prerequisites`, `dsa_curriculum_versions`, `student_dsa_progress`).
  - DAG & Seed: `backend/app/modules/dsa/dag.py` (3-color DFS cycle detector + Kahn's topological sort), `backend/app/modules/dsa/seed.py` (complete 15-stage taxonomy with staged `PLANNED/DRAFT/AVAILABLE` availability).
  - APIs: `backend/app/modules/dsa/{schemas,service,router}.py` (`/api/v1/dsa/categories`, `/topics`, `/topics/{id}`, `/roadmap`, `/progress`) and admin DAG CRUD + versioning in `backend/app/modules/admin/router.py`.
  - Frontend: `frontend/src/pages/DsaExplorerPage.tsx`, `frontend/src/pages/DsaTopicDetailPage.tsx`, updated `services/api.ts` and `App.tsx`.
  - Tests: `backend/tests/test_dsa_dag.py`.

## Phase 04 — DSA Learning Experience
- **Date:** 2026-12-15
- **Status:** Implemented (Awaiting Review before Phase 05)
- **Deliverables Created:**
  - Models & Migration: `dsa_lessons`, `dsa_problems`, `dsa_problem_attempts`, `student_dsa_reviews` in `backend/app/modules/dsa/models.py` and `backend/alembic/versions/0003_dsa_learning_experience.py`.
  - Lesson Seed: `backend/app/modules/dsa/lessons_seed.py` (20 structured C++ lesson modules covering all 21 Phase 04 areas, visual step configs, Easy/Medium/Hard problems, and checkpoint quizzes).
  - APIs: `GET /dsa/topics/{id}/lessons` (strips `correct_index`/`explanation`), `POST /dsa/lessons/{id}/progress`, `POST /dsa/problems/{id}/attempt`, `POST /dsa/topics/{id}/checkpoint`, `GET /dsa/revision`.
  - Frontend: Interactive 6-step `UNDERSTAND -> VISUALIZE -> IMPLEMENT -> PRACTISE -> ASSESS -> REVISE` workspace in `frontend/src/pages/DsaTopicDetailPage.tsx` and `frontend/src/services/api.ts`.
  - Tests: `backend/tests/test_dsa_lessons.py`.

## Phase 05 — Skill DNA and Assessments
- **Date:** 2026-12-15
- **Status:** Implemented (Awaiting Review before Phase 06)
- **Deliverables Created:**
  - Models & Migration: `skills`, `skill_prerequisites`, `assessments`, `questions`, `assessment_attempts`, `assessment_responses`, `student_skill_mastery` in `backend/app/modules/assessments/models.py` and `backend/alembic/versions/0004_skill_dna_and_assessments.py`.
  - Diagnostic Seed: `backend/app/modules/assessments/seed.py` (11 core skills, prerequisite edges, 12-question diagnostic covering MCQ, Output Prediction, Conceptual, Code Tracing, Algorithm Selection, and Problem Solving).
  - APIs: `GET /assessments`, `GET /assessments/{id}`, `POST /assessments/{id}/start` (`QuestionStudentOut` excludes `correct_answer`), `POST /attempts/{id}/submit` (ownership-verified server-side grading), `GET /skills/me`, and `POST /admin/assessments`.
  - Frontend: `frontend/src/pages/SkillDnaPage.tsx`, updated `services/api.ts`, `AppShell.tsx`, and `App.tsx`.
  - Tests: `backend/tests/test_skill_dna.py`.

## Phase 06 — Personalized Roadmap and Daily Missions
- **Date:** 2026-12-15
- **Status:** Implemented (Awaiting Review before Phase 07)
- **Deliverables Created:**
  - Models & Migration: `career_tracks`, `career_track_skills`, `roadmap_enrollments`, `roadmap_items`, `daily_missions`, `mission_completions` in `backend/app/modules/roadmaps/models.py` and `backend/alembic/versions/0005_roadmaps_and_missions.py`.
  - Seed & Engine: `backend/app/modules/roadmaps/seed.py` (8 career tracks), `backend/app/modules/roadmaps/service.py` (topological roadmap generator + Skill DNA gap prioritization + time-budget-aware daily mission scheduler).
  - APIs: `GET /roadmaps/tracks`, `POST /roadmaps/enroll`, `GET /roadmaps/me`, `GET /missions/today`, `POST /missions/{id}/complete`, `POST /missions/{id}/reschedule`, `GET /analytics/weekly`.
  - Frontend: `frontend/src/pages/MyRoadmapPage.tsx`, `frontend/src/pages/DailyMissionsPage.tsx`, updated `services/api.ts` and `App.tsx`.
  - Tests: `backend/tests/test_roadmaps_missions.py`.

## Phase 07 — Competitive Programming Tracker
- **Date:** 2026-12-15
- **Status:** Implemented (Awaiting Review before Phase 08)
- **Deliverables Created:**
  - Models & Migration: `platform_accounts`, `platform_snapshots`, `coding_submissions`, `contest_history`, `achievements`, `sync_jobs`, `sync_logs`, `coding_goals` in `backend/app/modules/competitive/models.py` and `backend/alembic/versions/0006_competitive_programming.py`.
  - Connectors & Worker: `connectors/{base,codeforces,hackerrank,codechef}.py`, `normalizer.py`, and `app/workers/runner.py` (`FOR UPDATE SKIP LOCKED`, SSRF-allowlisted Codeforces API, submission deduplication, no unauthorized scraping).
  - APIs: `GET /platforms`, `POST /platforms/connect`, `DELETE /platforms/{id}`, `POST /platforms/{id}/sync`, `POST /competitive/evidence`, `GET /competitive/summary`, `GET /competitive/history`, `GET /competitive/accounts`, `POST /competitive/goals`.
  - Frontend: `frontend/src/pages/CompetitiveTrackerPage.tsx` (3 separate platform cards, Codeforces sync, HackerRank/CodeChef evidence, Coding Intelligence, goals).
  - Tests: `backend/tests/test_competitive.py`.

## Phase 08 — Unified Analytics Dashboard
- **Date:** 2026-12-15
- **Status:** Implemented (Awaiting Review before Phase 09)
- **Deliverables Created:**
  - Backend: `backend/app/modules/analytics/{schemas,service,router}.py` (`GET /api/v1/analytics/dashboard` aggregating persisted profile, Skill DNA, 15-stage DSA mastery, today's missions, 90-day activity heatmap, separate CP cards/ratings, goals, and data source transparency).
  - Frontend: Installed `recharts`; built `frontend/src/pages/DashboardPage.tsx` with Recharts BarChart/LineChart, 90-day heatmap, separate CP cards, and transparency footer; updated `services/api.ts`, `AppShell.tsx`, `App.tsx`.
  - Tests: `backend/tests/test_analytics.py`.

## Phase 09 — Administration
- **Date:** 2026-12-15
- **Status:** Implemented (Awaiting Review before Phase 10)
- **Deliverables Created:**
  - Models & Migration: `DsaResource` (`dsa_resources`) in `backend/app/modules/dsa/models.py` and `backend/alembic/versions/0007_admin_resources.py`.
  - Admin Module: `backend/app/modules/admin/{schemas,service,router}.py` (MFA-protected user/role/status management, DSA lesson upsert, resource CRUD, assessment list/create, career track CRUD, filtered audit log, and anonymized cohort analytics).
  - Frontend: `frontend/src/pages/AdminPage.tsx` (MFA-gated Admin Console), updated `services/api.ts`, `AppShell.tsx`, `App.tsx`.
  - Tests: `backend/tests/test_admin.py`.

## Phase 10 — Security Hardening and Release
- **Date:** 2026-12-15
- **Status:** Completed
- **Deliverables Created:**
  - Hardening: `RequestSizeLimitMiddleware` (1 MiB cap) in `backend/app/core/security.py`, `validate_production_secrets()` in `backend/app/core/config.py`, Journey 5 cross-student IDOR & security tests in `backend/tests/test_security_journey5.py`.
  - E2E & Release Docs: `frontend/playwright.config.ts`, `frontend/e2e/responsive.spec.ts` (`360px`–`1440px`), expanded `frontend/src/App.test.tsx`, `frontend/vite.config.ts` chunk splitting, `.github/workflows/ci.yml` (Gitleaks, Bandit, Semgrep, pip-audit, npm audit, Trivy, Pytest, Vitest), `docs/pilot-release.md`, and `harness/security-review/phase10-report.md`.
  - Dependency Security Fix: Upgraded `react-router-dom` (`^7.18.7`), `vite` (`^7.3.8`), and `vitest` (`^4.1.12`) with `@rollup/wasm-node` override, eliminating all High/Critical `npm audit` findings (`0 vulnerabilities`).

## Post-Phase 10 — UI Functionality, Interaction & Integration Audit
- **Date:** 2026-12-15
- **Status:** Completed (No Deployment Executed)
- **Key Fixes & Enhancements:**
  - `frontend/src/services/api.ts`: Auto-hydrate in-memory CSRF token via `/auth/csrf` on mutating requests after page reload.
  - `frontend/src/components/DsaDagGraph.tsx` & `DsaExplorerPage.tsx`: Added interactive pan/zoom/fit/reset Prerequisite DAG canvas with prerequisite highlighting and focused node panel alongside Stage List fallback.
  - `frontend/src/layouts/AppShell.tsx` & `index.css`: Smooth grid-row mobile drawer, `Escape` close, `Admin` mobile link, `prefers-reduced-motion` CSS transitions, and `React.lazy` code-splitting in `App.tsx` (reducing initial entry JS from 768 kB to 45.04 kB).
  - `DsaTopicDetailPage.tsx`, `DailyMissionsPage.tsx`, `MyRoadmapPage.tsx`, `CompetitiveTrackerPage.tsx`, `AdminPage.tsx`: Added error/loading states, problem notes persistence, live revision queue fetch, goal platform selector, and goals/evidence lists.
  - Report: `docs/ui-functional-audit.md`.
