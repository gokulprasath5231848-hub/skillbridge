# API Contracts — CIT SkillBridge (`/api/v1`)

## 1. Global Conventions
- **Base Prefix:** `/api/v1`
- **Auth Mechanism:** Server-managed `HttpOnly`, `Secure` (prod), `SameSite=Lax` session cookie (`sb_session`).
- **CSRF Protection:** State-changing requests (`POST`, `PUT`, `PATCH`, `DELETE`) require `X-CSRF-Token` header matching the session's CSRF token.
- **Validation:** Strict Pydantic v2 schemas (`extra="forbid"` on request DTOs).
- **Pagination:** `limit` (default 20, max 100) and `offset` / cursor.
- **Error Envelope:** Generic production errors `{ "error": { "code": "...", "message": "...", "request_id": "..." } }` — never expose stack traces or SQL errors.

## 2. System & Health
| Method | Path | Auth | Purpose |
|---|---|---|---|
| `GET` | `/api/v1/health` | Public | Liveness & PostgreSQL connectivity check |
| `GET` | `/api/v1/auth/csrf` | Session | Issue/refresh CSRF token for SPA |

## 3. Authentication & User Profile
| Method | Path | Auth | Rate Limit | Notes |
|---|---|---|---|---|
| `POST` | `/api/v1/auth/register` | Public | Strict (5/min/IP) | Always assigns `STUDENT` role; ignores any role field. |
| `POST` | `/api/v1/auth/login` | Public | Strict (5/min/IP+email) | Argon2id verify; rotates session; Admin requires TOTP MFA step if enabled. |
| `POST` | `/api/v1/auth/mfa/verify` | Pre-MFA Session | Strict | Completes Admin TOTP verification and upgrades session. |
| `POST` | `/api/v1/auth/logout` | Authenticated | Standard | Revokes current session in DB and clears cookie. |
| `POST` | `/api/v1/auth/forgot-password` | Public | Strict | Always returns generic 200 to prevent email enumeration. |
| `POST` | `/api/v1/auth/reset-password` | Public | Strict | Validates single-use hashed token, updates password, revokes all sessions. |
| `GET` | `/api/v1/users/me` | Authenticated | Standard | Returns user + `student_profile` (never `password_hash` or `mfa_secret`). |
| `PATCH` | `/api/v1/users/me` | Authenticated | Standard | Updates profile, preferences, privacy settings; `role` is immutable here. |

## 4. Skill DNA & Assessments
| Method | Path | Auth | Ownership / Rule |
|---|---|---|---|
| `GET` | `/api/v1/assessments` | Authenticated | Lists published diagnostic & topic assessments. |
| `GET` | `/api/v1/assessments/{id}` | Authenticated | Assessment metadata (no questions/answers). |
| `POST` | `/api/v1/assessments/{id}/start` | Authenticated | Creates `assessment_attempt`; returns questions **without** `correct_answer` or `explanation`. |
| `POST` | `/api/v1/attempts/{id}/submit` | Owner (`attempt.user_id`) | Grades on backend, stores `assessment_responses`, updates `student_skill_mastery`, returns score & explanations. |
| `GET` | `/api/v1/skills/me` | Authenticated | Returns current student's Skill DNA profile, weak/strong skills, and prerequisite gaps. |

## 5. DSA Mastery
| Method | Path | Auth | Notes |
|---|---|---|---|
| `GET` | `/api/v1/dsa/categories` | Authenticated | Lists all 15 stages ordered by `stage_number`. |
| `GET` | `/api/v1/dsa/topics` | Authenticated | Filterable by `category_id`, `availability_status`, `search`. |
| `GET` | `/api/v1/dsa/topics/{id}` | Authenticated | Topic metadata, prerequisites, unlock status, and student mastery state. |
| `GET` | `/api/v1/dsa/roadmap` | Authenticated | Full prerequisite DAG nodes & edges with student unlock/mastery states. |
| `GET` | `/api/v1/dsa/topics/{id}/lessons` | Authenticated | Structured lesson content (objectives, analogy, visual config, pseudocode, C++ code, complexity, edge cases). |
| `POST` | `/api/v1/dsa/lessons/{id}/progress` | Authenticated | Marks lesson read (`NOT_STARTED` -> `LEARNING`); cannot grant `MASTERED`. |
| `POST` | `/api/v1/dsa/assessments/{id}/submit` | Authenticated | Submits topic checkpoint; updates `student_dsa_progress` mastery state. |
| `GET` | `/api/v1/dsa/progress` | Authenticated | Student's overall DSA mastery breakdown across stages. |
| `GET` | `/api/v1/dsa/revision` | Authenticated | Spaced revision queue (`student_dsa_reviews` due items). |

## 6. Roadmaps & Daily Missions
| Method | Path | Auth | Notes |
|---|---|---|---|
| `GET` | `/api/v1/roadmaps/me` | Authenticated | Active career track, topological learning sequence, unlocked/completed items. |
| `GET` | `/api/v1/missions/today` | Authenticated | Today's time-budgeted missions (lesson, practice, revision, quiz). |
| `POST` | `/api/v1/missions/{id}/complete` | Owner (`mission.user_id`) | Logs completion, actual minutes, updates streak & progress. |
| `GET` | `/api/v1/analytics/weekly` | Authenticated | Weekly study minutes, mission completion rate, mastery delta. |

## 7. Competitive Programming Intelligence
| Method | Path | Auth | Security & Normalization Rules |
|---|---|---|---|
| `GET` | `/api/v1/platforms` | Authenticated | Lists supported platforms & sync capabilities. |
| `POST` | `/api/v1/platforms/connect` | Authenticated | Validates handle format (strict regex); never accepts passwords/cookies. |
| `DELETE` | `/api/v1/platforms/{id}` | Owner (`account.user_id`) | Unlinks platform account & deletes owned snapshots/jobs. |
| `POST` | `/api/v1/platforms/{id}/sync` | Owner + Rate Limited | Enqueues `sync_jobs` row for Codeforces; rejects unauthorized auto-sync for manual-evidence platforms. |
| `GET` | `/api/v1/competitive/summary` | Authenticated | Separate platform cards (Codeforces, HackerRank, CodeChef) — never combined into one rating. |
| `GET` | `/api/v1/competitive/history` | Authenticated | Append-only rating history & contest participation per platform. |
| `GET` | `/api/v1/competitive/accounts` | Authenticated | Linked accounts with `verification_method` & `last_synced_at`. |

## 8. Administration (`ADMIN` + MFA Required)
| Method | Path | Auth | Notes |
|---|---|---|---|
| `POST` | `/api/v1/admin/dsa/topics` | `ADMIN` + MFA | Creates topic; writes `audit_events` & `dsa_curriculum_versions`. |
| `PATCH` | `/api/v1/admin/dsa/topics/{id}` | `ADMIN` + MFA | Updates topic or prerequisites; rejects DAG cycles (`422`). |
| `POST` | `/api/v1/admin/dsa/lessons` | `ADMIN` + MFA | Creates/updates structured lesson content & availability state. |
| `POST` | `/api/v1/admin/assessments` | `ADMIN` + MFA | Creates diagnostic or checkpoint assessment & questions. |
| `GET` | `/api/v1/admin/audit-events` | `ADMIN` + MFA | Paginated, filterable security & curriculum audit trail. |
