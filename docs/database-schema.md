# Database Schema — CIT SkillBridge

## 1. Design Standards
- **Engine:** PostgreSQL 16+
- **Primary Keys:** `UUID` (generated via `gen_random_uuid()` or Python `uuid4`)
- **Timestamps:** `TIMESTAMPTZ` in UTC (`created_at`, `updated_at`)
- **Integrity:** Explicit foreign keys, `ON DELETE CASCADE` only for strictly owned child records, `CHECK` constraints for enums/ranges, and composite `UNIQUE` constraints for deduplication.
- **History Preservation:** Competitive programming ratings (`platform_snapshots`) and audit logs (`audit_events`) are append-only.
- **Ownership:** Every student-owned table includes `user_id` (FK -> `users.id`) enforced at the repository layer.

## 2. Entity Relationship Overview

```mermaid
erDiagram
    users ||--o| student_profiles : has
    users ||--o{ user_sessions : owns
    users ||--o{ assessment_attempts : takes
    users ||--o{ student_skill_mastery : tracks
    users ||--o{ student_dsa_progress : tracks
    users ||--o{ roadmap_enrollments : enrolls
    users ||--o{ daily_missions : receives
    users ||--o{ platform_accounts : links

    dsa_categories ||--o{ dsa_topics : contains
    dsa_topics ||--o{ dsa_topic_prerequisites : requires
    dsa_topics ||--o{ dsa_lessons : has
    dsa_topics ||--o{ dsa_problems : includes

    career_tracks ||--o{ career_track_skills : defines
    roadmap_enrollments ||--o{ roadmap_items : generates

    platform_accounts ||--o{ platform_snapshots : records
    platform_accounts ||--o{ coding_submissions : syncs
    platform_accounts ||--o{ contest_history : syncs
    platform_accounts ||--o{ sync_jobs : schedules
```

## 3. Core Entities by Domain

### A. Core Account & Security Entities
1. **`roles`**: `id (UUID PK)`, `name (UNIQUE: STUDENT, ADMIN, MENTOR, INSTRUCTOR)`, `description`.
2. **`users`**: `id (UUID PK)`, `email (UNIQUE, CIT/valid email)`, `password_hash (Argon2id)`, `role_id (FK)`, `is_active`, `email_verified_at`, `mfa_enabled`, `mfa_secret_encrypted`, `failed_login_attempts`, `locked_until`, `deleted_at (nullable, retention)`, `created_at`, `updated_at`.
3. **`student_profiles`**: `id (UUID PK)`, `user_id (UUID UNIQUE FK)`, `full_name`, `department`, `academic_year`, `semester`, `preferred_language (default 'cpp')`, `career_interest`, `weekly_study_hours`, `learning_preferences (JSONB)`, `privacy_settings (JSONB)`.
4. **`user_sessions`**: `id (UUID PK)`, `user_id (FK)`, `token_hash (UNIQUE SHA-256)`, `csrf_token_hash`, `ip_address`, `user_agent`, `expires_at`, `revoked_at`, `created_at`.
5. **`password_reset_tokens`**: `id (UUID PK)`, `user_id (FK)`, `token_hash (UNIQUE)`, `expires_at`, `used_at`, `created_at`.
6. **`audit_events`**: `id (UUID PK)`, `actor_user_id (FK nullable)`, `event_type`, `target_type`, `target_id`, `ip_address`, `metadata (JSONB, no secrets/passwords)`, `created_at`.

### B. Skill & Assessment Entities (Skill DNA)
1. **`skills`**: `id (UUID PK)`, `slug (UNIQUE)`, `name`, `category`, `description`.
2. **`skill_prerequisites`**: `skill_id (FK)`, `prerequisite_skill_id (FK)`, `PRIMARY KEY (skill_id, prerequisite_skill_id)`.
3. **`assessments`**: `id (UUID PK)`, `title`, `assessment_type (DIAGNOSTIC | TOPIC_CHECKPOINT)`, `dsa_topic_id (FK nullable)`, `time_limit_minutes`, `is_published`.
4. **`questions`**: `id (UUID PK)`, `assessment_id (FK)`, `skill_id (FK)`, `question_type (MCQ | OUTPUT_PREDICTION | CONCEPTUAL | CODE_TRACING | ALGORITHM_SELECTION)`, `prompt_markdown`, `code_snippet`, `options (JSONB)`, `correct_answer (never serialized pre-submit)`, `explanation`, `difficulty`.
5. **`assessment_attempts`**: `id (UUID PK)`, `user_id (FK)`, `assessment_id (FK)`, `status (IN_PROGRESS | SUBMITTED)`, `score_percent`, `started_at`, `submitted_at`.
6. **`assessment_responses`**: `id (UUID PK)`, `attempt_id (FK)`, `question_id (FK)`, `submitted_answer`, `is_correct`, `answered_at`.
7. **`student_skill_mastery`**: `id (UUID PK)`, `user_id (FK)`, `skill_id (FK)`, `proficiency_score (0..100)`, `status (WEAK | DEVELOPING | STRONG)`, `last_assessed_at`, `UNIQUE (user_id, skill_id)`.

### C. DSA Mastery Entities
1. **`dsa_categories`**: `id (UUID PK)`, `stage_number (INT UNIQUE)`, `slug (UNIQUE)`, `title`, `description`.
2. **`dsa_topics`**: `id (UUID PK)`, `category_id (FK)`, `slug (UNIQUE)`, `title`, `difficulty`, `availability_status (PLANNED | DRAFT | AVAILABLE | REVIEWED)`, `sort_order`, `version (INT)`.
3. **`dsa_topic_prerequisites`**: `topic_id (FK)`, `prerequisite_topic_id (FK)`, `PRIMARY KEY (topic_id, prerequisite_topic_id)`, `CHECK (topic_id <> prerequisite_topic_id)`.
4. **`dsa_curriculum_versions`**: `id (UUID PK)`, `changed_by (FK users)`, `change_summary`, `snapshot (JSONB)`, `created_at`.
5. **`dsa_lessons`**: `id (UUID PK)`, `topic_id (FK)`, `title`, `learning_objectives (JSONB)`, `analogy_md`, `explanation_md`, `visual_config (JSONB)`, `walkthrough_md`, `pseudocode`, `cpp_code`, `time_complexity`, `space_complexity`, `edge_cases (JSONB)`, `common_mistakes (JSONB)`, `availability_status`.
6. **`dsa_resources`**: `id (UUID PK)`, `topic_id (FK)`, `title`, `resource_type`, `url`, `source_name`, `verification_status`.
7. **`dsa_problems`**: `id (UUID PK)`, `topic_id (FK)`, `slug (UNIQUE)`, `title`, `difficulty (EASY | MEDIUM | HARD)`, `pattern`, `learning_objective`, `source_platform`, `external_url`, `explanation_ref`, `verification_status`.
8. **`dsa_assessments`** / **`dsa_assessment_attempts`**: Links topic checkpoints to `assessments` and `assessment_attempts`.
9. **`dsa_problem_attempts`**: `id (UUID PK)`, `user_id (FK)`, `problem_id (FK)`, `status (ATTEMPTED | SOLVED | NEEDS_REVIEW)`, `notes`, `attempted_at`.
10. **`student_dsa_progress`**: `id (UUID PK)`, `user_id (FK)`, `topic_id (FK)`, `mastery_state (NOT_STARTED | LEARNING | PRACTICING | MASTERED | NEEDS_REVISION)`, `lesson_completed_at`, `last_practiced_at`, `mastery_score`, `UNIQUE (user_id, topic_id)`.
11. **`student_dsa_reviews`**: `id (UUID PK)`, `user_id (FK)`, `topic_id (FK)`, `due_at`, `interval_days`, `last_reviewed_at`, `review_outcome`.

### D. Roadmap & Daily Missions Entities
1. **`career_tracks`**: `id (UUID PK)`, `slug (UNIQUE)`, `title`, `description`, `suggested_hours_per_week`, `is_active`.
2. **`career_track_skills`**: `id (UUID PK)`, `track_id (FK)`, `skill_id (FK nullable)`, `dsa_topic_id (FK nullable)`, `priority_order`, `is_required`.
3. **`roadmap_enrollments`**: `id (UUID PK)`, `user_id (FK)`, `track_id (FK)`, `status (ACTIVE | PAUSED | COMPLETED)`, `created_at`.
4. **`roadmap_items`**: `id (UUID PK)`, `enrollment_id (FK)`, `dsa_topic_id (FK)`, `sequence_order`, `status (LOCKED | UNLOCKED | COMPLETED)`, `unlocked_at`.
5. **`daily_missions`**: `id (UUID PK)`, `user_id (FK)`, `mission_date (DATE)`, `mission_type (LESSON | PRACTICE | REVISION | QUIZ)`, `target_id (UUID)`, `estimated_minutes`, `status (PENDING | COMPLETED | RESCHEDULED | SKIPPED)`, `UNIQUE (user_id, mission_date, mission_type, target_id)`.
6. **`mission_completions`**: `id (UUID PK)`, `mission_id (FK UNIQUE)`, `user_id (FK)`, `actual_minutes`, `completed_at`.

### E. Competitive Programming Entities
1. **`platform_accounts`**: `id (UUID PK)`, `user_id (FK)`, `platform (CODEFORCES | HACKERRANK | CODECHEF)`, `handle`, `profile_url`, `verification_method (API_VERIFIED | MANUAL_EVIDENCE | UNVERIFIED)`, `last_synced_at`, `sync_status`, `UNIQUE (user_id, platform)`.
2. **`platform_snapshots`**: `id (UUID PK)`, `platform_account_id (FK)`, `current_rating`, `max_rating`, `rank_label`, `problems_solved_count`, `source_type (AUTO_SYNC | MANUAL)`, `retrieved_at`.
3. **`coding_submissions`**: `id (UUID PK)`, `platform_account_id (FK)`, `external_submission_id`, `problem_name`, `problem_url`, `tags (JSONB)`, `verdict`, `language`, `submitted_at`, `source_type`, `UNIQUE (platform_account_id, external_submission_id)`.
4. **`contest_history`**: `id (UUID PK)`, `platform_account_id (FK)`, `external_contest_id`, `contest_name`, `rank`, `old_rating`, `new_rating`, `contest_date`, `UNIQUE (platform_account_id, external_contest_id)`.
5. **`achievements`**: `id (UUID PK)`, `user_id (FK)`, `platform_account_id (FK nullable)`, `title`, `category`, `evidence_url`, `verification_status (PENDING | VERIFIED | REJECTED)`, `issued_at`.
6. **`sync_jobs`**: `id (UUID PK)`, `platform_account_id (FK)`, `job_type`, `status (QUEUED | RUNNING | SUCCEEDED | FAILED)`, `attempts`, `next_run_at`, `locked_at`, `error_message`.
7. **`sync_logs`**: `id (UUID PK)`, `sync_job_id (FK)`, `status`, `items_processed`, `duration_ms`, `message`, `created_at`.

### F. Future Extensible Entities (Schema Reserved)
- `projects`, `project_submissions` (ProjectForge)
- `placement_opportunities`, `verified_requirements` (Placement Intelligence — requires `source_url`, `verification_status`, `last_checked_at`)
- `mentorship_requests` (Senior Connect)

## 4. Data Retention & Account Deletion
- Account deletion requests soft-delete `users.deleted_at` immediately, revoke all `user_sessions`, and schedule hard-deletion/anonymization of PII within 30 days.
- Anonymized aggregate statistics and `audit_events` (with PII stripped) are retained for security compliance.
