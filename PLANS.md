# PLANS.md — CIT SkillBridge Development Roadmap & Milestones

Development follows 11 strictly gated phases (Phase 00 through Phase 10). Work proceeds one phase at a time; each phase requires passing its acceptance criteria before advancing.

---

## Phase 00 — Planning and Project Definition (Current)
- **Scope:** Inspect workspace, establish repository structure, and author foundational architecture, curriculum, database, API, security, and deployment specifications.
- **Deliverables:** `AGENTS.md`, `GOALS.md`, `PLANS.md`, `README.md`, `docs/architecture.md`, `docs/security-policy.md`, `docs/database-schema.md`, `docs/api-contracts.md`, `docs/deployment.md`, `harness/build-log.md`.
- **Acceptance Criteria:** All planning documents created, internally consistent across modules/schemas/APIs/security controls, and reviewed before any application code is written.

## Phase 01 — Project Foundation
- **Scope:** Scaffold `frontend/` (React, Vite, TypeScript, Tailwind CSS, React Router, TanStack Query) and `backend/` (Python 3.12+, FastAPI, Pydantic v2, SQLAlchemy 2, Alembic), PostgreSQL via `docker-compose.yml`, `.env.example`, configuration management, `/api/v1/health` checks, base UI layout with light/dark theme tokens, and CI workflow.
- **Acceptance Criteria:** Frontend and backend start cleanly via Docker Compose/local dev, PostgreSQL connection succeeds, Alembic baseline migration runs, health check endpoint returns `200 OK`, and CI pipeline passes lint/build.

## Phase 02 — Authentication and Student Management
- **Scope:** Argon2id password hashing, server-managed cookie sessions (`HttpOnly`, `Secure`, `SameSite`), session rotation/revocation, registration, login, logout, email verification, short-lived password reset, Admin MFA (TOTP), RBAC (`STUDENT`, `ADMIN`), student profile & privacy settings, rate limiting, and audit logging.
- **Acceptance Criteria:** Full auth flows work end-to-end; Pytest suite proves session security, RBAC enforcement, Admin MFA, and zero cross-student access (IDOR tests).

## Phase 03 — DSA Curriculum Foundation
- **Scope:** Implement DSA relational models, seed the complete 15-stage DSA taxonomy with `PLANNED`/`DRAFT`/`AVAILABLE`/`REVIEWED` states, DAG prerequisite validation (cycle detection), category/topic/subtopic explorer, interactive prerequisite graph view, topic detail shell, and admin curriculum/DAG management with versioned history.
- **Acceptance Criteria:** All 15 stages seeded; DAG cycle insertion rejected; prerequisites unlock topics accurately; responsive UI tested at 360px–1440px.

## Phase 04 — DSA Learning Experience
- **Scope:** Author structured C++ lesson content (objectives, analogy, visualization, walkthrough, pseudocode, C++ code, complexity, edge cases, common mistakes, exercises, checkpoints) for core Stages 1–11 fundamentals (foundations, complexity, arrays, strings, searching, sorting, hashing, two pointers, sliding window, linked lists, stacks, queues, recursion, backtracking, trees, heaps, graph fundamentals, BFS/DFS, greedy fundamentals, basic DP). Implement `UNDERSTAND -> VISUALIZE -> IMPLEMENT -> PRACTISE -> ASSESS -> REVISE` flow and problem catalogue.
- **Acceptance Criteria:** Core topics reach `AVAILABLE`/`REVIEWED` state; students can complete lessons, study interactive visualizations, log practice exercises, and submit checkpoints with mastery state transitions.

## Phase 05 — Skill DNA and Assessments
- **Scope:** Diagnostic question bank (MCQ, output prediction, conceptual, code-tracing, algorithm selection), server-side assessment engine (answers never leaked before submission), topic mastery calculation, weak/strong skill analysis, assessment history, and Skill DNA profile UI.
- **Acceptance Criteria:** Diagnostic assessment runs end-to-end; correct answers are absent from pre-submit API payloads; weak topics accurately trigger prerequisite recommendations.

## Phase 06 — Personalized Roadmap and Daily Missions
- **Scope:** Career track definitions (Software Engineer / DSA pathway fully implemented), rule-based roadmap generator using Skill DNA + DSA DAG, time-budget-aware daily mission scheduler, weekly goals, streaks, rescheduling, and revision queue integration.
- **Acceptance Criteria:** Completing Skill DNA generates a valid topological learning sequence; daily missions respect the student's configured weekly study budget and update on completion.

## Phase 07 — Competitive Programming Tracker
- **Scope:** Implement `connectors/base.py`, `codeforces.py` (official Codeforces API with rate limiting, retries, timeouts, SSRF allowlist, submission deduplication), `hackerrank.py` and `codechef.py` (authorized profile linking + evidence-based manual submissions with verification status), PostgreSQL background worker (`sync_jobs`), and normalizer.
- **Acceptance Criteria:** Codeforces handles sync via background worker without blocking requests; duplicate submissions are idempotent; HackerRank/CodeChef never scrape or store credentials; separate platform cards render accurately.

## Phase 08 — Unified Analytics Dashboard
- **Scope:** Student dashboard aggregating SkillBridge competency, DSA mastery breakdown, weekly learning progress, Codeforces/CodeChef/HackerRank separate cards and rating charts, activity heatmap, personal coding goals, and skill-gap recommendations.
- **Acceptance Criteria:** All dashboard widgets render persisted backend data (or clearly labeled dev demo data), handle loading/empty/error states, and pass responsive & accessibility checks.

## Phase 09 — Administration
- **Scope:** Admin interface for managing DSA categories/topics/lessons/resources, assessments, career tracks, student accounts/roles, platform connector settings, audit event logs, and anonymized cohort analytics.
- **Acceptance Criteria:** Admin-only routes enforce MFA + `ADMIN` role; audit events record all curriculum and role mutations; cohort analytics expose no PII.

## Phase 10 — Security Hardening and Release
- **Scope:** Full test execution (Pytest unit/integration/security, Vitest, Playwright E2E across 360px–1440px), Gitleaks, Semgrep, Bandit, `pip-audit`, `npm audit`, Trivy, OWASP ZAP baseline, backup/restore verification, and staging pilot deployment.
- **Acceptance Criteria:** Zero critical/high security findings; all E2E user journeys (Journeys 1–5) pass; backup restoration verified; staging deployment documented.
