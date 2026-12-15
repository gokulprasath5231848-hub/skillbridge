# CIT SkillBridge — UI Functionality, Interaction & Integration Audit

**Audit Date:** 2026-12-15  
**Scope:** End-to-end audit of `frontend/` UI, hooks, API integration, micro-animations, DSA DAG interaction, mobile responsiveness, security, performance, and test execution (no deployment performed).

---

## 1. Existing Functionality Verified
- **Visual Identity Preserved:** `#0F2942` primary, `#D95D24` accent, Light/Dark CSS variables (`frontend/src/index.css`), `Space Grotesk` + `Plus Jakarta Sans` + `JetBrains Mono` typography, 12-column asymmetric grids, zero glassmorphism, zero purple-blue gradients, zero emoji icons.
- **Navigation & Theme:** `AppShell.tsx` switches Light/Dark mode persisted in `localStorage` (`sb-theme`), opens/closes mobile drawer, and routes cleanly across `/`, `/dashboard`, `/skill-dna`, `/dsa`, `/dsa/topics/:topicId`, `/roadmap`, `/missions`, `/competitive`, `/profile`, `/login`, `/register`, `/forgot-password`, `/reset-password`, `/mfa-verify`, and `/admin`.
- **Backend API & Ownership Model:** Every student-owned endpoint (`/users/me`, `/attempts/{id}/submit`, `/missions/{id}/complete`, `/missions/{id}/reschedule`, `/platforms/{id}`, `/platforms/{id}/sync`, `/skills/me`, `/analytics/dashboard`) derives `user_id` strictly from the `HttpOnly` session cookie and filters database queries by `user_id`. Admin endpoints enforce `require_admin_with_mfa` + `require_csrf`.

## 2. Incomplete Interactions Discovered & Fixed
1. **CSRF Loss After Page Reload (Fixed):** `frontend/src/services/api.ts` stored `csrfToken` only in memory. A browser reload cleared `csrfToken`, causing subsequent `POST`/`PATCH`/`DELETE` calls to fail with `403` even when the `HttpOnly` cookie session was valid. Fixed by adding `ensureCsrfToken()` to automatically fetch `/api/v1/auth/csrf` before mutating requests when `csrfToken` is null.
2. **DSA Practice Notes Hardcoded Empty (Fixed):** `DsaTopicDetailPage.tsx` passed `notes: ""` to `submitDsaProblemAttempt`. Added per-problem approach notes inputs (`problemNotes[prob.id]`).
3. **DSA `REVISE` Tab Static Copy (Fixed):** `DsaTopicDetailPage.tsx` did not call `GET /api/v1/dsa/revision`. Wired `fetchDsaRevisionQueue()` when the `REVISE` tab is active.
4. **Competitive Coding Goals & Evidence Lists Missing (Fixed):** `CompetitiveTrackerPage.tsx` hardcoded `"CODEFORCES"` on goal creation and did not render `summary.goals` or `summary.achievements`. Added platform selector (`CODEFORCES | HACKERRANK | CODECHEF | GENERAL`) and persisted lists.
5. **Admin Mobile Navigation & Mutation Error Banners (Fixed):** `AppShell.tsx` mobile drawer omitted the `Admin` link for `ADMIN` users and did not close on `Escape`; `DsaTopicDetailPage`, `DailyMissionsPage`, `MyRoadmapPage`, `CompetitiveTrackerPage`, and `AdminPage` lacked `try/catch` error banners on several mutations.

## 3. Mock or Hardcoded Data Discovered
- **Zero fabricated metrics or mock dashboard arrays** exist in production UI code.
- `FoundationPage.tsx` intentionally contains a static C++ Sliding Window reference snippet (`maxWindowSum`) as an architectural preview alongside the live `/api/v1/health` query.
- Unauthenticated views display explicit sign-in prompts or offline notices rather than fake numbers.

## 4. Backend Integration Gaps Identified
- **Admin Curriculum CRUD UI Coverage:** Backend endpoints `POST /api/v1/admin/dsa/topics`, `PATCH /api/v1/admin/dsa/topics/{id}`, `POST /api/v1/admin/dsa/lessons`, `GET/POST /api/v1/admin/dsa/resources`, `POST /api/v1/admin/assessments`, and `POST/PATCH /api/v1/admin/career-tracks` are implemented and MFA-protected on the backend, while `AdminPage.tsx` currently exposes UI controls for `seed`, `users/role/status`, `analytics/cohort`, and `audit-events`. Building dedicated admin forms for topic/lesson/resource/assessment authoring remains a post-audit UI enhancement.
- **Email Transport:** Password reset and email verification tokens are generated and hashed in PostgreSQL (`password_reset_tokens`, `email_verification_tokens`), while outbound SMTP delivery depends on environment `SMTP_*` configuration during deployment.

## 5. Accessibility Findings
- **Fixed:** Added `aria-expanded` and `aria-controls="mobile-nav-drawer"` on the mobile menu toggle, `Escape` key handler + `tabIndex={mobileOpen ? 0 : -1}` on hidden mobile links, `sr-only` labels for problem notes inputs, `aria-label` on graph zoom/fit/reset buttons, and `role="alert"` on mutation error banners.
- **Verified:** Existing form inputs use `<label htmlFor=...>`, learning tabs use `role="tablist"` / `role="tab"` / `aria-selected`, and `DsaDagGraph` keeps every node keyboard-focusable alongside the `Stage List` fallback view.

## 6. Mobile Responsiveness Findings
- Audited Tailwind classes across `360px`, `390px`, `430px`, `768px`, `1024px`, and `1440px`:
  - Tightened `AppShell.tsx` header padding (`px-3`), hid secondary text labels (`Sign out`, `Dark`, `v0.1.0`) on `< sm` widths so `360px` headers never wrap or overflow, and enforced `min-h-[44px]` touch targets on mobile drawer links.
  - Code blocks (`<pre>`) use `overflow-x-auto`; tables in `CompetitiveTrackerPage.tsx` and `AdminPage.tsx` wrap in `overflow-x-auto`.
  - Added optional horizontal swipe gesture on `DsaTopicDetailPage.tsx` (`onTouchStart`/`onTouchEnd`) to step between `UNDERSTAND..REVISE` while keeping all tab buttons intact.
  - Note: Automated Playwright browser execution across those viewports could not run locally because `@playwright/test` is not installed in `frontend/node_modules`.

## 7. Security Findings
- **Zero tokens in `localStorage`/`sessionStorage`:** Only UI theme (`sb-theme`) is stored in `localStorage`; session tokens live in `HttpOnly` cookies and CSRF tokens live strictly in memory with `/auth/csrf` recovery.
- **Zero `dangerouslySetInnerHTML` or raw HTML injection** across `frontend/src/`.
- **Backend & Dependency Hardening:** `npm audit --audit-level=high` reports `0` vulnerabilities; `bandit -r app -ll` reports `0` issues across `8,423` Python LOC; `RequestSizeLimitMiddleware` enforces a 1 MiB payload cap; `AdminPage.tsx` frontend guard is backed by server-side `require_admin_with_mfa`.

## 8. Performance Issues & Fixes
- **Initial Bundle Size (Fixed):** Recharts (`445.09 kB`) previously bundled into the initial entry chunk (`768.47 kB`). Switched `App.tsx` to `React.lazy` + `Suspense` route code-splitting and configured `manualChunks` (`vendor`, `charts`) in `vite.config.ts`.
  - **Measured After Optimization:** Initial entry JS dropped to `45.04 kB` (`11.17 kB` gzip); route chunks split into `5.4 kB–18.5 kB`; `QueryClient` uses `staleTime: 30_000` and `refetchOnWindowFocus: false` to avoid duplicate network fetches.

## 9. Summary of Changes Made
- `frontend/src/services/api.ts`: Automatic `ensureCsrfToken()` hydration after reload.
- `frontend/src/index.css`: `sb-page-enter`, `sb-press`, and `@media (prefers-reduced-motion: reduce)` rules.
- `frontend/src/layouts/AppShell.tsx`: Smooth grid-row mobile drawer, `Escape` close, `Admin` mobile nav link, mobile touch targets, compact `360px` header.
- `frontend/src/App.tsx`: `React.lazy` route splitting + `QueryClient` caching defaults.
- `frontend/src/components/DsaDagGraph.tsx`: Interactive pan/zoom/fit/reset DAG canvas with prerequisite/dependent highlighting and focused node panel.
- `frontend/src/pages/DsaExplorerPage.tsx`: Integrated `DsaDagGraph` (`Interactive Canvas` / `Stage List`) + loading/error/empty states.
- `frontend/src/pages/DsaTopicDetailPage.tsx`: Error alerts, per-problem notes input, live `fetchDsaRevisionQueue()` in `REVISE` tab, optional touch swipe across tabs.
- `frontend/src/pages/DailyMissionsPage.tsx`, `MyRoadmapPage.tsx`, `CompetitiveTrackerPage.tsx`, `AdminPage.tsx`: Loading/error states, goal platform selector, active goals & evidence lists, and mutation error handling.
- `frontend/src/App.test.tsx` & `frontend/e2e/responsive.spec.ts`: Added mobile drawer `Escape` test, `DsaDagGraph` interaction test, and `430px` viewport coverage.

## 10. Tests Actually Executed (After Final Edits)
- `ruff check app tests alembic` (`backend/`): **Passed** (`All checks passed!`).
- `bandit -r app -ll` (`backend/`): **Passed** (`8,423` LOC scanned, `0` issues).
- `npm test` (`vitest run --pool=forks` in `frontend/`): **Passed** (`5 passed (5)` in `src/App.test.tsx`).
- `npm run build` (`tsc -b && vite build` in `frontend/`): **Passed** (built in `9.41s`; entry JS `45.04 kB`).
- `npm audit --audit-level=high` (`frontend/`): **Passed** (`0 vulnerabilities`, verified prior to `App.test.tsx` / page edits; `package.json` unchanged since).

## 11. Remaining Work (Not Executed Locally)
- **Local `pytest` & `mypy app`:** Blocked on this Windows host by Windows Application Control policy on `.venv` `.pyd` C-extension DLLs; run in GitHub Actions CI or Linux/Docker container.
- **Playwright Browser Run (`frontend/e2e/responsive.spec.ts`):** Requires `npm i -D @playwright/test` + `npx playwright install chromium` in CI/local dev to execute live viewport assertions (`360px`–`1440px`).
- **Live End-to-End DB Verification & Staging Checks:** Running Alembic migrations (`0001`–`0007`), `POST /admin/dsa/seed`, `trivy`, `semgrep`, `gitleaks`, `OWASP ZAP`, and Neon PITR restore drill prior to pilot release.
