# System Architecture — CIT SkillBridge

## 1. High-Level Architecture

CIT SkillBridge is designed as a **modular monolith** backed by **PostgreSQL 16+** and a **PostgreSQL-backed background worker**. This avoids premature microservice complexity while enforcing strict internal module boundaries.

```mermaid
flowchart LR
    Browser["Student / Admin Browser (React + Vite + TS)"]
    API["FastAPI Modular Monolith (/api/v1)"]
    Worker["Background Sync Worker (Python)"]
    DB[("PostgreSQL 16+ (Source of Truth + Job Queue)")]
    CF["Codeforces Official API (Allowlisted)"]

    Browser -- "HTTPS / Cookie Session + CSRF" --> API
    API -- "SQLAlchemy 2.0 (App Role)" --> DB
    Worker -- "SKIP LOCKED Job Polling" --> DB
    Worker -- "Allowlisted HTTPS + Timeout + Rate Limit" --> CF
```

## 2. Backend Module Design (`backend/app/`)

Every domain module under `backend/app/modules/` follows a strict 4-layer separation:
- `router.py` — FastAPI route handlers, request/response validation, dependency injection of auth/ownership guards.
- `service.py` — Business logic, DAG validation, mastery scoring, roadmap generation, transaction boundaries.
- `repository.py` — Parameterized SQLAlchemy 2.0 queries; no business decisions.
- `schemas.py` — Pydantic v2 request/response DTOs (explicit allowlisted fields, never ORM models directly).
- `models.py` — SQLAlchemy 2.0 declarative models (or imported from `app/models/`).

### Backend Modules
| Module | Responsibility |
|---|---|
| `auth` | Registration, Argon2id hashing, server-managed sessions, cookie rotation, email verification, password reset, Admin TOTP MFA, RBAC dependencies. |
| `students` | Student profile (department, year, semester, preferred language, career interests, weekly study budget), learning preferences, privacy settings. |
| `skills` | Skill taxonomy, prerequisite graph, student skill mastery state, Skill DNA profile aggregation. |
| `assessments` | Diagnostic & topic assessments, question bank, anti-leak pre-submit serialization, server-side grading, attempt history. |
| `dsa` | 15-stage curriculum, DAG prerequisite validator & versioning, structured lessons, problem catalogue, mastery state machine, spaced revision queue. |
| `roadmaps` | Career tracks, rule-based gap analysis, topological learning sequence generation, milestone tracking. |
| `missions` | Daily mission generation from skill gaps + study budget, weekly goals, streaks, rescheduling, completion tracking. |
| `competitive` | `connectors/` (`base.py`, `codeforces.py`, `hackerrank.py`, `codechef.py`), `normalizer.py`, `service.py`, sync job enqueueing, separate platform analytics. |
| `analytics` | Unified student dashboard aggregations, weekly progress, coding activity heatmap, personal coding goals, anonymized admin cohort metrics. |
| `admin` | Curriculum/DAG CRUD, lesson & assessment authoring, career track management, student/role administration, audit log queries. |
| `workers` | Standalone worker process polling `sync_jobs` with `FOR UPDATE SKIP LOCKED`, exponential backoff retries, dead-letter state, and SSRF-safe outbound HTTP client. |

## 3. Frontend Architecture (`frontend/src/`)

### Directory Layout
- `components/` — Accessible, reusable UI primitives (buttons, inputs, modals, tables, badges, skeletons, empty/error states) styled via CSS design tokens.
- `layouts/` — `StudentLayout`, `AdminLayout`, `AuthLayout`, responsive navigation rail/drawer tested at `360px`, `390px`, `768px`, `1024px`, `1440px`.
- `pages/` — Route-level views mapped to Student, Admin, and planned Mentor interfaces.
- `features/` — Domain-colocated components, hooks, and Zod schemas (`auth`, `skill-dna`, `dsa`, `roadmap`, `missions`, `competitive`, `dashboard`, `admin`, `planned`).
- `hooks/` — Shared React Query hooks, theme (light/dark) hook, debounced filters.
- `services/` — Typed `fetch` API client with CSRF header injection, `credentials: "include"`, and normalized error handling.
- `types/` — Shared TypeScript interfaces matching `docs/api-contracts.md`.

### Three Interface Surfaces
1. **Student Application (MVP):** Dashboard, Skill DNA, My Roadmap, DSA Mastery, Daily Missions, Competitive Tracker, Planned Views (Projects, Placement Intelligence, Achievement Vault), Profile & Settings.
2. **Admin Interface (MVP):** Student & Role Management, DSA Curriculum & DAG Editor, Lesson/Resource/Assessment/Career Track Management, Platform Connector Config, Audit Events, Anonymized Cohort Analytics.
3. **Mentor Interface (Future):** Permission-scoped student progress, project evaluations, mentoring requests.

## 4. DSA Curriculum & Mastery Design

### 15-Stage Curriculum Hierarchy
1. **Stage 1 — Programming Foundations:** Fundamentals, variables/types, operators, conditions, loops, functions, arrays/strings basics, pointers/references, recursion basics, memory basics, time/space complexity, Big O/Omega/Theta, best/average/worst case.
2. **Stage 2 — Arrays, Strings & Basic Algorithms:** Traversal, insert/delete, searching, reverse, rotation, subarrays, prefix sums, difference arrays, two pointers, sliding window, fast/slow pointers, hash tables/maps/sets, frequency counting, Kadane's, matrix/spiral traversal, basic math.
3. **Stage 3 — Searching & Sorting:** Linear, binary search, binary search on answer, lower/upper bound, rotated arrays, 2D matrix search, ternary search; bubble, selection, insertion, merge, quick, heap, counting, radix, bucket sort, custom comparators, stability.
4. **Stage 4 — Linked Lists:** Singly, doubly, circular, traversal, insert/delete, reversal, middle, Floyd's cycle detection, merge sorted, intersection, advanced problems.
5. **Stage 5 — Stacks, Queues & Deques:** Stack ops & apps, queue, circular queue, deque, priority queue, monotonic stack/queue, infix/postfix/prefix, expression evaluation, next greater element, largest rectangle in histogram.
6. **Stage 6 — Recursion & Backtracking:** Basics, recursion trees, base conditions, complexity, subsets, subsequences, permutations, combinations, combination sum, N-Queens, Sudoku, maze, word search, branch & bound basics.
7. **Stage 7 — Trees:** Fundamentals, binary trees, preorder/inorder/postorder/level-order, height/depth, diameter, balanced trees, BST (insert/delete), LCA, construction, serialization, AVL, Red-Black, tree DP.
8. **Stage 8 — Heaps & Tries:** Min/max heap, ops, construction, heap sort, PQ apps, top K, K-way merge, trie, prefix search, word dictionary, bitwise trie, advanced trie.
9. **Stage 9 — Graph Algorithms:** Fundamentals, directed/undirected/weighted, adj matrix/list, BFS, DFS, connected components, cycle detection, bipartite, topological sort (Kahn's), Dijkstra, Bellman-Ford, Floyd-Warshall, MST (Prim's, Kruskal's), DSU, SCC (Kosaraju, Tarjan), bridges, articulation points, shortest paths, tree-based graph algos, LCA.
10. **Stage 10 — Greedy Algorithms:** Fundamentals, activity selection, interval scheduling, fractional knapsack, job sequencing, Huffman coding, meeting rooms, interval merging, greedy proofs, exchange arguments.
11. **Stage 11 — Dynamic Programming:** Fundamentals, memoization, tabulation, state definition/transitions, space optimization, Fibonacci, climbing stairs, house robber, 0/1 & unbounded knapsack, coin change, subset sum, partition, LCS, LIS, edit distance, MCM, grid/interval/tree/bitmask/digit/graph DP, advanced optimization.
12. **Stage 12 — Bit Manipulation & Mathematics:** Binary representation, AND/OR/XOR, shifts, set/unset/count bits, power of 2, bitmasking, GCD/LCM, Euclidean/extended, Sieve, prime factorization, modular arithmetic/exponentiation, fast exponentiation, combinatorics, number theory.
13. **Stage 13 — String Algorithms:** Traversal, naive matching, KMP, Z algorithm, Rabin-Karp, rolling hash, prefix functions, Manacher's, suffix arrays, LCP, advanced matching.
14. **Stage 14 — Advanced Data Structures:** Fenwick Tree (BIT), Segment Tree, lazy propagation, Sparse Table, persistent DS, ordered sets/maps, Suffix Array, Heavy-Light Decomposition, Centroid Decomposition, advanced range queries.
15. **Stage 15 — Advanced Competitive Programming:** Network/max flow (Ford-Fulkerson, Edmonds-Karp), bipartite matching, advanced graph techniques, Convex Hull Trick, D&C DP optimization, advanced number theory, game theory (Grundy), computational geometry, sweep line.

### Content Availability & Mastery State Machines
- **Content Availability:** `PLANNED` -> `DRAFT` -> `AVAILABLE` -> `REVIEWED`.
- **Learning Flow:** `UNDERSTAND -> VISUALIZE -> IMPLEMENT -> PRACTISE -> ASSESS -> REVISE`.
- **Mastery States:** `NOT_STARTED` -> `LEARNING` -> `PRACTICING` -> `MASTERED` / `NEEDS_REVISION`.
- **Rule:** Viewing a lesson transitions `NOT_STARTED` -> `LEARNING`. Achieving `MASTERED` requires passing the topic checkpoint assessment and logged practice evidence across difficulty tiers.

## 5. Technical Risks & Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Codeforces API rate limits or downtime | Stale CP stats | Background `sync_jobs` worker with exponential backoff, per-user cooldowns, and cached `platform_snapshots`. |
| HackerRank/CodeChef lack public official APIs | Incomplete auto-sync | Authorized profile URLs + evidence-based manual submissions with explicit `verification_status`; zero scraping. |
| DAG cycles introduced by admin edits | Broken roadmap generation | Server-side cycle detection (Kahn's/DFS) before committing `dsa_topic_prerequisites`, plus versioned curriculum history. |
| IDOR or privilege escalation | Student data breach | Mandatory `current_user.id` ownership filters in repositories; separate admin router + MFA; automated cross-student Pytest suite. |
| Scope creep into code execution / ProjectForge | Delayed core MVP | Strictly defer code execution and non-MVP modules; keep clean schema extension points. |
