export interface HealthStatus {
  status: string;
  service: string;
  environment: string;
  database: string;
}

export interface StudentProfile {
  full_name: string;
  department: string | null;
  academic_year: number | null;
  semester: number | null;
  preferred_language: "cpp" | "java" | "python";
  career_interest: string | null;
  weekly_study_hours: number;
  learning_preferences: Record<string, unknown>;
  privacy_settings: Record<string, unknown>;
}

export interface UserMe {
  id: string;
  email: string;
  role: "STUDENT" | "ADMIN" | "MENTOR" | "INSTRUCTOR";
  is_active: boolean;
  email_verified_at: string | null;
  mfa_enabled: boolean;
  mfa_verified: boolean;
  profile: StudentProfile | null;
}

export interface AuthActionResponse {
  message: string;
  mfa_required: boolean;
  csrf_token: string | null;
  role: string | null;
}

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";

let csrfToken: string | null = null;
let csrfRefreshPromise: Promise<string | null> | null = null;

export function setCsrfToken(token: string | null): void {
  csrfToken = token;
}

const CSRF_EXEMPT_PATHS = new Set([
  "/auth/login",
  "/auth/register",
  "/auth/forgot-password",
  "/auth/reset-password",
  "/auth/verify-email",
]);

async function ensureCsrfToken(path: string, method: string): Promise<string | null> {
  if (!["POST", "PUT", "PATCH", "DELETE"].includes(method) || CSRF_EXEMPT_PATHS.has(path)) {
    return null;
  }
  if (csrfToken) return csrfToken;
  if (!csrfRefreshPromise) {
    csrfRefreshPromise = fetch(`${API_BASE_URL}/auth/csrf`, {
      method: "GET",
      credentials: "include",
      headers: { Accept: "application/json" },
    })
      .then(async (res) => {
        if (!res.ok) return null;
        const data = (await res.json()) as AuthActionResponse;
        if (data.csrf_token) setCsrfToken(data.csrf_token);
        return data.csrf_token;
      })
      .catch(() => null)
      .finally(() => {
        csrfRefreshPromise = null;
      });
  }
  return csrfRefreshPromise;
}

async function apiRequest<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const method = (options.method ?? "GET").toUpperCase();
  const headers = new Headers(options.headers);
  headers.set("Accept", "application/json");
  if (options.body && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  const activeCsrf = await ensureCsrfToken(path, method);
  if (activeCsrf) {
    headers.set("X-CSRF-Token", activeCsrf);
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    method,
    credentials: "include",
    headers,
  });

  if (!response.ok) {
    let detail = `Request failed (${response.status})`;
    try {
      const errData = (await response.json()) as { detail?: string };
      if (errData.detail) detail = errData.detail;
    } catch {
      // keep generic error
    }
    throw new Error(detail);
  }

  return (await response.json()) as T;
}

export function fetchHealthStatus(): Promise<HealthStatus> {
  return apiRequest<HealthStatus>("/health");
}

export async function refreshCsrfToken(): Promise<AuthActionResponse> {
  const res = await apiRequest<AuthActionResponse>("/auth/csrf");
  if (res.csrf_token) setCsrfToken(res.csrf_token);
  return res;
}

export function registerStudent(payload: {
  email: string;
  password: string;
  full_name: string;
  department?: string;
  academic_year?: number;
  semester?: number;
  preferred_language?: string;
  career_interest?: string;
  weekly_study_hours?: number;
}): Promise<AuthActionResponse> {
  return apiRequest<AuthActionResponse>("/auth/register", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function loginUser(payload: {
  email: string;
  password: string;
}): Promise<AuthActionResponse> {
  const res = await apiRequest<AuthActionResponse>("/auth/login", {
    method: "POST",
    body: JSON.stringify(payload),
  });
  if (res.csrf_token) setCsrfToken(res.csrf_token);
  return res;
}

export async function verifyMfa(code: string): Promise<AuthActionResponse> {
  const res = await apiRequest<AuthActionResponse>("/auth/mfa/verify", {
    method: "POST",
    body: JSON.stringify({ code }),
  });
  if (res.csrf_token) setCsrfToken(res.csrf_token);
  return res;
}

export async function logoutUser(): Promise<AuthActionResponse> {
  const res = await apiRequest<AuthActionResponse>("/auth/logout", {
    method: "POST",
  });
  setCsrfToken(null);
  return res;
}

export function forgotPassword(email: string): Promise<AuthActionResponse> {
  return apiRequest<AuthActionResponse>("/auth/forgot-password", {
    method: "POST",
    body: JSON.stringify({ email }),
  });
}

export function resetPassword(payload: {
  token: string;
  new_password: string;
}): Promise<AuthActionResponse> {
  return apiRequest<AuthActionResponse>("/auth/reset-password", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function fetchMe(): Promise<UserMe> {
  return apiRequest<UserMe>("/users/me");
}

export interface DsaCategory {
  id: string;
  stage_number: number;
  slug: string;
  title: string;
  description: string;
  topic_count: number;
}

export interface DsaTopicSummary {
  id: string;
  category_id: string;
  stage_number: number;
  parent_topic_id: string | null;
  slug: string;
  title: string;
  difficulty: string;
  availability_status: "PLANNED" | "DRAFT" | "AVAILABLE" | "REVIEWED";
  sort_order: number;
  prerequisite_ids: string[];
  is_unlocked: boolean;
  mastery_state: "NOT_STARTED" | "LEARNING" | "PRACTICING" | "MASTERED" | "NEEDS_REVISION";
}

export interface DsaPrerequisiteRef {
  id: string;
  slug: string;
  title: string;
  availability_status: string;
  mastery_state: string;
}

export interface DsaTopicDetail extends DsaTopicSummary {
  summary: string;
  version: number;
  prerequisites: DsaPrerequisiteRef[];
  dependents: DsaPrerequisiteRef[];
}

export interface DsaRoadmap {
  nodes: Array<{
    id: string;
    slug: string;
    title: string;
    stage_number: number;
    availability_status: string;
    is_unlocked: boolean;
    mastery_state: string;
  }>;
  edges: Array<{
    source_id: string;
    target_id: string;
  }>;
}

export interface DsaProgressSummary {
  total_topics: number;
  available_topics: number;
  mastered_count: number;
  practicing_count: number;
  learning_count: number;
  needs_revision_count: number;
}

export function fetchDsaCategories(): Promise<DsaCategory[]> {
  return apiRequest<DsaCategory[]>("/dsa/categories");
}

export function fetchDsaTopics(params?: {
  category_id?: string;
  availability_status?: string;
  search?: string;
}): Promise<DsaTopicSummary[]> {
  const qs = new URLSearchParams();
  if (params?.category_id) qs.set("category_id", params.category_id);
  if (params?.availability_status) qs.set("availability_status", params.availability_status);
  if (params?.search) qs.set("search", params.search);
  const query = qs.toString();
  return apiRequest<DsaTopicSummary[]>(`/dsa/topics${query ? `?${query}` : ""}`);
}

export function fetchDsaTopicDetail(topicId: string): Promise<DsaTopicDetail> {
  return apiRequest<DsaTopicDetail>(`/dsa/topics/${topicId}`);
}

export function fetchDsaRoadmap(): Promise<DsaRoadmap> {
  return apiRequest<DsaRoadmap>("/dsa/roadmap");
}

export interface DsaProblem {
  id: string;
  slug: string;
  title: string;
  difficulty: "EASY" | "MEDIUM" | "HARD";
  pattern: string;
  learning_objective: string;
  source_platform: string;
  external_url: string | null;
  verification_status: string;
  user_status: "ATTEMPTED" | "SOLVED" | "NEEDS_REVIEW" | null;
  user_notes: string;
}

export interface DsaVisualStep {
  label: string;
  array: Array<string | number>;
  active: number[];
}

export interface DsaLesson {
  id: string;
  topic_id: string;
  title: string;
  learning_objectives: string[];
  analogy_md: string;
  explanation_md: string;
  visual_config: { steps?: DsaVisualStep[] };
  walkthrough_md: string;
  pseudocode: string;
  cpp_code: string;
  time_complexity: string;
  space_complexity: string;
  edge_cases: string[];
  common_mistakes: string[];
  checkpoint_questions: Array<{
    index: number;
    prompt: string;
    options: string[];
  }>;
  availability_status: string;
  problems: DsaProblem[];
}

export interface DsaCheckpointResult {
  score_percent: number;
  passed: boolean;
  mastery_state: string;
  next_review_at: string;
  results: Array<{
    index: number;
    selected_index: number;
    correct_index: number;
    is_correct: boolean;
    explanation: string;
  }>;
}

export interface DsaRevisionItem {
  topic_id: string;
  topic_title: string;
  mastery_state: string;
  due_at: string;
  interval_days: number;
  last_reviewed_at: string | null;
}

export function fetchDsaTopicLesson(topicId: string): Promise<DsaLesson> {
  return apiRequest<DsaLesson>(`/dsa/topics/${topicId}/lessons`);
}

export function markDsaLessonProgress(
  lessonId: string
): Promise<{ mastery_state: string }> {
  return apiRequest<{ mastery_state: string }>(
    `/dsa/lessons/${lessonId}/progress`,
    { method: "POST" }
  );
}

export function submitDsaProblemAttempt(
  problemId: string,
  payload: { status: "ATTEMPTED" | "SOLVED" | "NEEDS_REVIEW"; notes: string }
): Promise<{ problem_status: string; mastery_state: string }> {
  return apiRequest<{ problem_status: string; mastery_state: string }>(
    `/dsa/problems/${problemId}/attempt`,
    {
      method: "POST",
      body: JSON.stringify(payload),
    }
  );
}

export function submitDsaCheckpoint(
  topicId: string,
  answers: number[]
): Promise<DsaCheckpointResult> {
  return apiRequest<DsaCheckpointResult>(`/dsa/topics/${topicId}/checkpoint`, {
    method: "POST",
    body: JSON.stringify({ answers }),
  });
}

export interface AssessmentSummary {
  id: string;
  slug: string;
  title: string;
  description: string;
  assessment_type: string;
  time_limit_minutes: number;
  question_count: number;
}

export interface StudentQuestion {
  id: string;
  skill_id: string;
  skill_name: string;
  question_type: string;
  prompt_markdown: string;
  code_snippet: string | null;
  options: string[];
  difficulty: string;
  sort_order: number;
}

export interface AssessmentStart {
  attempt_id: string;
  assessment_id: string;
  title: string;
  time_limit_minutes: number;
  started_at: string;
  questions: StudentQuestion[];
}

export interface SkillMastery {
  skill_id: string;
  slug: string;
  name: string;
  category: string;
  proficiency_score: number;
  status: "WEAK" | "DEVELOPING" | "STRONG";
  dsa_topic_slug: string | null;
  last_assessed_at: string;
}

export interface AttemptSubmitResult {
  attempt_id: string;
  score_percent: number;
  correct_count: number;
  total_questions: number;
  submitted_at: string;
  feedback: Array<{
    question_id: string;
    skill_name: string;
    submitted_answer: string;
    correct_answer: string;
    is_correct: boolean;
    explanation: string;
  }>;
  weak_skills: SkillMastery[];
  strong_skills: SkillMastery[];
  recommended_prerequisites: string[];
}

export interface SkillDnaProfile {
  overall_score: number | null;
  assessed_count: number;
  skills: SkillMastery[];
  weak_skills: SkillMastery[];
  developing_skills: SkillMastery[];
  strong_skills: SkillMastery[];
  recommended_prerequisites: string[];
  attempt_history: Array<{
    attempt_id: string;
    assessment_id: string;
    assessment_title: string;
    status: string;
    score_percent: number | null;
    started_at: string;
    submitted_at: string | null;
  }>;
}

export function fetchAssessments(): Promise<AssessmentSummary[]> {
  return apiRequest<AssessmentSummary[]>("/assessments");
}

export function startAssessment(assessmentId: string): Promise<AssessmentStart> {
  return apiRequest<AssessmentStart>(`/assessments/${assessmentId}/start`, {
    method: "POST",
  });
}

export function submitAssessmentAttempt(
  attemptId: string,
  responses: Array<{ question_id: string; selected_answer: string }>
): Promise<AttemptSubmitResult> {
  return apiRequest<AttemptSubmitResult>(`/attempts/${attemptId}/submit`, {
    method: "POST",
    body: JSON.stringify({ responses }),
  });
}

export interface CareerTrack {
  id: string;
  slug: string;
  title: string;
  description: string;
  suggested_hours_per_week: number;
  is_active: boolean;
}

export interface RoadmapItem {
  id: string;
  dsa_topic_id: string;
  topic_slug: string;
  topic_title: string;
  stage_number: number;
  sequence_order: number;
  status: "LOCKED" | "UNLOCKED" | "COMPLETED";
  mastery_state: string;
  is_weak_skill_gap: boolean;
}

export interface RoadmapMe {
  enrollment_id: string;
  track_slug: string;
  track_title: string;
  total_items: number;
  completed_items: number;
  recommended_next: RoadmapItem | null;
  items: RoadmapItem[];
}

export interface DailyMission {
  id: string;
  mission_date: string;
  mission_type: "LESSON" | "PRACTICE" | "REVISION" | "QUIZ";
  target_id: string;
  title: string;
  estimated_minutes: number;
  status: "PENDING" | "COMPLETED" | "RESCHEDULED" | "SKIPPED";
}

export interface DailyMissionsToday {
  mission_date: string;
  daily_budget_minutes: number;
  planned_minutes: number;
  missions: DailyMission[];
}

export interface WeeklyAnalytics {
  weekly_target_minutes: number;
  completed_minutes: number;
  missions_completed: number;
  missions_total: number;
  streak_days: number;
  completion_rate_percent: number;
  last_completed_at: string | null;
}

export function fetchCareerTracks(): Promise<CareerTrack[]> {
  return apiRequest<CareerTrack[]>("/roadmaps/tracks");
}

export function enrollCareerTrack(trackSlug: string): Promise<RoadmapMe> {
  return apiRequest<RoadmapMe>("/roadmaps/enroll", {
    method: "POST",
    body: JSON.stringify({ track_slug: trackSlug }),
  });
}

export function fetchMyRoadmap(): Promise<RoadmapMe> {
  return apiRequest<RoadmapMe>("/roadmaps/me");
}

export function fetchTodayMissions(): Promise<DailyMissionsToday> {
  return apiRequest<DailyMissionsToday>("/missions/today");
}

export function completeDailyMission(
  missionId: string,
  actualMinutes: number
): Promise<DailyMission> {
  return apiRequest<DailyMission>(`/missions/${missionId}/complete`, {
    method: "POST",
    body: JSON.stringify({ actual_minutes: actualMinutes }),
  });
}

export function rescheduleDailyMission(missionId: string): Promise<DailyMission> {
  return apiRequest<DailyMission>(`/missions/${missionId}/reschedule`, {
    method: "POST",
  });
}

export interface PlatformCard {
  platform: "CODEFORCES" | "HACKERRANK" | "CODECHEF";
  connected: boolean;
  account_id: string | null;
  handle: string | null;
  profile_url: string | null;
  verification_method: string | null;
  sync_status: string | null;
  last_synced_at: string | null;
  current_rating: number | null;
  max_rating: number | null;
  rank_label: string | null;
  problems_solved_count: number;
  source_type: string | null;
}

export interface CompetitiveSummary {
  platform_cards: PlatformCard[];
  intelligence: {
    frequently_practiced: Array<{
      tag: string;
      total_attempts: number;
      accepted_count: number;
      acceptance_rate_percent: number;
    }>;
    weak_topic_signals: Array<{
      tag: string;
      total_attempts: number;
      accepted_count: number;
      acceptance_rate_percent: number;
    }>;
    total_submissions_analyzed: number;
    disclaimer: string;
  };
  achievements: Array<{
    id: string;
    platform: string;
    title: string;
    category: string;
    evidence_url: string | null;
    verification_status: string;
    issued_at: string;
  }>;
  goals: Array<{
    id: string;
    platform: string;
    title: string;
    target_value: number;
    current_value: number;
    status: string;
  }>;
}

export interface CompetitiveHistory {
  rating_series: Array<{
    platform: string;
    rating: number;
    recorded_at: string;
  }>;
  contests: Array<{
    platform: string;
    contest_name: string;
    rank: number | null;
    old_rating: number | null;
    new_rating: number | null;
    contest_date: string;
  }>;
}

export function fetchCompetitiveSummary(): Promise<CompetitiveSummary> {
  return apiRequest<CompetitiveSummary>("/competitive/summary");
}

export function fetchCompetitiveHistory(): Promise<CompetitiveHistory> {
  return apiRequest<CompetitiveHistory>("/competitive/history");
}

export function connectPlatform(payload: {
  platform: "CODEFORCES" | "HACKERRANK" | "CODECHEF";
  handle: string;
}): Promise<{ id: string }> {
  return apiRequest<{ id: string }>("/platforms/connect", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function syncPlatform(accountId: string): Promise<{ status: string }> {
  return apiRequest<{ status: string }>(`/platforms/${accountId}/sync`, {
    method: "POST",
  });
}

export function unlinkPlatform(accountId: string): Promise<{ message: string }> {
  return apiRequest<{ message: string }>(`/platforms/${accountId}`, {
    method: "DELETE",
  });
}

export function submitPlatformEvidence(payload: {
  platform: "HACKERRANK" | "CODECHEF";
  title: string;
  category: "BADGE" | "CERTIFICATION" | "RATING" | "CONTEST";
  evidence_url?: string;
  reported_rating?: number;
}): Promise<{ id: string }> {
  return apiRequest<{ id: string }>("/competitive/evidence", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function createCodingGoal(payload: {
  platform: "CODEFORCES" | "HACKERRANK" | "CODECHEF" | "GENERAL";
  title: string;
  target_value: number;
}): Promise<{ id: string }> {
  return apiRequest<{ id: string }>("/competitive/goals", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export interface DashboardAnalytics {
  student_name: string;
  career_goal: string;
  overall_skill_dna_score: number | null;
  recommended_next_topic_id: string | null;
  recommended_next_topic_title: string | null;
  weekly_progress: WeeklyAnalytics;
  today_missions: DailyMission[];
  stage_mastery: Array<{
    stage_number: number;
    title: string;
    total_topics: number;
    mastered_topics: number;
    learning_or_practicing: number;
  }>;
  platform_cards: PlatformCard[];
  rating_series: Array<{
    platform: string;
    rating: number;
    recorded_at: string;
  }>;
  activity_heatmap: Array<{
    activity_date: string;
    count: number;
  }>;
  coding_goals: Array<{
    id: string;
    platform: string;
    title: string;
    target_value: number;
    current_value: number;
    status: string;
  }>;
  skill_gap_recommendations: string[];
  data_sources_note: string;
  generated_at: string;
}

export interface AdminUserSummary {
  id: string;
  email: string;
  role: string;
  is_active: boolean;
  mfa_enabled: boolean;
  created_at: string;
}

export interface AdminAuditEvent {
  id: string;
  actor_user_id: string | null;
  event_type: string;
  target_type: string | null;
  target_id: string | null;
  ip_address: string | null;
  details: Record<string, unknown>;
  created_at: string;
}

export interface AnonymizedCohortAnalytics {
  total_students: number;
  active_students: number;
  verified_emails_count: number;
  average_skill_dna_score: number | null;
  dsa_mastered_records: number;
  dsa_learning_or_practicing_records: number;
  linked_codeforces_accounts: number;
  departments: Array<{ department: string; student_count: number }>;
}

export function fetchAdminUsers(): Promise<AdminUserSummary[]> {
  return apiRequest<AdminUserSummary[]>("/admin/users");
}

export function updateAdminUserRole(
  userId: string,
  roleName: string
): Promise<{ message: string }> {
  return apiRequest<{ message: string }>(`/admin/users/${userId}/role`, {
    method: "PATCH",
    body: JSON.stringify({ role_name: roleName }),
  });
}

export function updateAdminUserStatus(
  userId: string,
  isActive: boolean
): Promise<AdminUserSummary> {
  return apiRequest<AdminUserSummary>(`/admin/users/${userId}/status`, {
    method: "PATCH",
    body: JSON.stringify({ is_active: isActive }),
  });
}

export function fetchAdminAuditEvents(): Promise<AdminAuditEvent[]> {
  return apiRequest<AdminAuditEvent[]>("/admin/audit-events");
}

export function fetchAdminCohortAnalytics(): Promise<AnonymizedCohortAnalytics> {
  return apiRequest<AnonymizedCohortAnalytics>("/admin/analytics/cohort");
}

export function triggerAdminSeed(): Promise<{ message: string }> {
  return apiRequest<{ message: string }>("/admin/dsa/seed", { method: "POST" });
}

export function fetchDashboardAnalytics(): Promise<DashboardAnalytics> {
  return apiRequest<DashboardAnalytics>("/analytics/dashboard");
}

export function fetchWeeklyAnalytics(): Promise<WeeklyAnalytics> {
  return apiRequest<WeeklyAnalytics>("/analytics/weekly");
}

export function fetchMySkillDna(): Promise<SkillDnaProfile> {
  return apiRequest<SkillDnaProfile>("/skills/me");
}

export function fetchDsaRevisionQueue(): Promise<DsaRevisionItem[]> {
  return apiRequest<DsaRevisionItem[]>("/dsa/revision");
}

export function fetchDsaProgress(): Promise<DsaProgressSummary> {
  return apiRequest<DsaProgressSummary>("/dsa/progress");
}

export function updateProfile(
  payload: Partial<StudentProfile>
): Promise<UserMe> {
  return apiRequest<UserMe>("/users/me", {
    method: "PATCH",
    body: JSON.stringify(payload),
  });
}
