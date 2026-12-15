# CIT SkillBridge

**Learn. Build. Prove. Grow.**

CIT SkillBridge is a personalized learning intelligence and career development platform built for engineering students (starting with Chennai Institute of Technology). It unifies diagnostic skill assessment (**Skill DNA**), a structured 15-stage **DSA Mastery** curriculum, a rule-based **Personalized Roadmap & Daily Missions** engine, **Competitive Programming Intelligence** (Codeforces, HackerRank, CodeChef), and an extensible portfolio/placement foundation.

## Current Status
- **Active Phase:** Phase 00 — Planning and Project Definition
- **Implemented:** Architecture, curriculum taxonomy, database schema, API contracts, security policy, and deployment plan.

## Documentation Index
- [AGENTS.md](AGENTS.md) — Engineering, security, and workflow rules
- [GOALS.md](GOALS.md) — Product vision, scope matrix, and guardrails
- [PLANS.md](PLANS.md) — Phased implementation roadmap (Phases 00–10)
- [docs/architecture.md](docs/architecture.md) — System architecture & module design
- [docs/database-schema.md](docs/database-schema.md) — PostgreSQL entity relationships & constraints
- [docs/api-contracts.md](docs/api-contracts.md) — REST `/api/v1/` endpoint contracts
- [docs/security-policy.md](docs/security-policy.md) — OWASP ASVS 5.0.0 L2 security & threat model
- [docs/deployment.md](docs/deployment.md) — Environments, Docker Compose, backups, and CI/CD
- [harness/build-log.md](harness/build-log.md) — Milestone build & verification log

## Planned Technology Stack
- **Frontend:** React, Vite, TypeScript, Tailwind CSS, React Router, TanStack Query, Recharts, React Hook Form, Zod
- **Backend:** Python 3.12+, FastAPI, Pydantic v2, SQLAlchemy 2, Alembic
- **Database & Jobs:** PostgreSQL 16+ (primary store + background `sync_jobs` worker)
- **Testing & Security:** Pytest, Vitest, React Testing Library, Playwright, Gitleaks, Semgrep, Bandit, `pip-audit`, `npm audit`, Trivy, OWASP ZAP
