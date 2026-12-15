# Security Policy & Threat Model — CIT SkillBridge

## 1. Security Baseline
CIT SkillBridge targets **OWASP ASVS 5.0.0 Level 2**, **OWASP API Security Top 10**, and **NIST SSDF** practices from Phase 00 onward.

## 2. Threat Model & Mitigations

| Threat | OWASP Category | Mitigation |
|---|---|---|
| **Cross-Student Data Access (IDOR)** | API1: Broken Object Level Authorization | Derive `user_id` exclusively from server session. Every repository query for profiles, attempts, missions, or CP accounts filters by `user_id = current_user.id`. Automated cross-student Pytest suite verifies 403/404 isolation. |
| **Privilege Escalation** | API5: Broken Function Level Authorization | `STUDENT` registration hardcodes role. `PATCH /users/me` uses strict Pydantic allowlist excluding `role_id`. Admin endpoints require `require_admin_with_mfa` dependency. |
| **Credential Stuffing / Session Hijack** | ASVS V2 / V3 | Argon2id password hashing, per-IP + per-account rate limiting, account lockout backoff, `HttpOnly`/`Secure`/`SameSite=Lax` cookies, session rotation on login/MFA, single-use hashed reset tokens. |
| **CSRF on Cookie Sessions** | ASVS V4 | Synchronizer `X-CSRF-Token` header verified on all mutating endpoints. |
| **Pre-Submit Assessment Answer Leak** | API3: Broken Object Property Level Auth | Separate `QuestionStudentOut` schema omits `correct_answer` and `explanation` until `attempt.status == SUBMITTED`. |
| **SSRF via Competitive Platform Handles** | API7: Server-Side Request Forgery | Strict handle regex (`^[A-Za-z0-9_.-]{1,64}$`). Connectors use hardcoded allowlisted base URLs (`https://codeforces.com/api/`), disable redirects, enforce 10s timeout and 5 MB response cap. |
| **Stored XSS in Notes / Markdown** | ASVS V5 | React auto-escaping, safe Markdown renderer (no raw HTML, no `dangerouslySetInnerHTML`), strict `Content-Security-Policy` headers. |
| **Untrusted Code Execution** | RCE | Explicitly excluded from MVP. Future execution requires gVisor/Firecracker isolated sandboxes. |
| **Unauthorized Scraping / Credential Harvesting** | Privacy / ToS | Never collect external platform passwords/cookies. Only official Codeforces API + authorized/manual evidence for HackerRank/CodeChef. |

## 3. Security Monitoring & Audit Logging
Record to `audit_events` (excluding passwords, session tokens, cookies, and unnecessary PII):
- Authentication failures, lockouts, password reset requests/completions.
- Authorization failures (`403`) and admin MFA challenges.
- Role changes and account deletions.
- Unusual sync bursts or worker failures.
- All Admin curriculum, assessment, and user management mutations.

## 4. CI/CD Security Tooling Gate
Every pull request and release candidate must run:
- **Secrets:** `gitleaks`
- **Python SAST & Dependencies:** `bandit`, `semgrep`, `pip-audit`
- **Frontend Dependencies:** `npm audit`
- **Container Scanning:** `trivy`
- **Dynamic Testing (Staging):** `OWASP ZAP` baseline scan
- **Automated Security Tests:** Pytest RBAC, IDOR, CSRF, SSRF, and answer-leakage suites.

Critical and High findings block production release.
