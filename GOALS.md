# GOALS.md — CIT SkillBridge Product Vision & Scope

## 1. Identity
- **Name:** CIT SkillBridge
- **Tagline:** Learn. Build. Prove. Grow.
- **Category:** Personalized Learning Intelligence and Career Development Platform
- **Initial Audience:** Engineering students at Chennai Institute of Technology (CIT)
- **Long-Term Audience:** Engineering students across multiple colleges and institutions

## 2. Core Student Questions
Every student using CIT SkillBridge must be able to answer:
1. **Where am I technically?** (Skill DNA diagnostic profile)
2. **What skills am I missing?** (Prerequisite & career-track gap analysis)
3. **What should I learn next?** (DAG-validated personalized roadmap)
4. **How should I practise?** (Targeted DSA lessons, exercises, daily missions)
5. **How can I demonstrate my knowledge?** (Assessments, verified CP profiles, Achievement Vault)
6. **How am I progressing towards my career objective?** (Mastery analytics & weekly progress)

## 3. Continuous Learning Loop
**ASSESS -> LEARN -> PRACTISE -> BUILD -> TRACK -> PROVE -> GROW**

## 4. Product Scope Matrix

| Module | MVP Status | Scope Summary |
|---|---|---|
| **1. Auth & Student Profile** | Full MVP | Registration, login/logout, email verification, password reset, student profile, privacy settings, `STUDENT`/`ADMIN` RBAC, Admin MFA, extensible to `MENTOR`/`INSTRUCTOR`. |
| **2. Skill DNA** | Full MVP | Diagnostic question bank (MCQ, output prediction, code tracing, conceptual, algorithm selection), server-side scoring, weak/strong topic detection, initial skill profile. |
| **3. DSA Mastery** | Full MVP | Complete 15-stage curriculum taxonomy, DAG prerequisite graph, `UNDERSTAND -> VISUALIZE -> IMPLEMENT -> PRACTISE -> ASSESS -> REVISE` flow, rich C++ lessons for core stages, staged availability (`PLANNED/DRAFT/AVAILABLE/REVIEWED`), mastery state machine, problem catalogue (metadata + external links, no code execution). |
| **4. Personalized Roadmap & Daily Missions** | Full MVP | Rule-based roadmap engine (Software Development / DSA pathway full MVP), career track definitions, time-budget-aware daily missions, streaks, rescheduling, weekly targets. |
| **5. Competitive Programming Intelligence** | Full MVP | Official Codeforces API sync (ratings, contests, submissions, tags, deduplication); authorized/evidence-based HackerRank & CodeChef profile linking; separate platform cards (never combined into one artificial score); topic signal analytics. |
| **6. Unified Analytics Dashboard** | Full MVP | SkillBridge competency overview, DSA mastery stats, weekly learning progress, CP platform cards, activity heatmap, personal goals, transparent data sources. |
| **7. Administration** | Full MVP | Curriculum/DAG management, lesson/resource/assessment/career-track CRUD, student/role management, anonymized cohort analytics, audit event viewer. |
| **8. ProjectForge** | Planned / Extensible | Schema & placeholder module for project statements, milestones, GitHub/demo links, rubrics. |
| **9. Placement Intelligence** | Planned / Extensible | Schema & verified-source structure for company profiles & eligibility (no unverified rumors). |
| **10. Achievement Vault** | Planned / Extensible | Evidence-based portfolio & verification status tracking. |
| **11. Senior Connect** | Planned / Future | Mentorship requests, project reviews, privacy-preserving contact sharing (no public messaging in MVP). |

## 5. Non-Goals & Guardrails
- No superficial gamification, artificial XP leaderboards, or combined CP ratings.
- No online untrusted code execution engine in MVP.
- No unauthorized web scraping or credential collection for external coding platforms.
- No unverified placement rumors presented as official eligibility rules.
