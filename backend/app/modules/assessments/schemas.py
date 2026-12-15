import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class AssessmentSummaryOut(BaseModel):
    id: uuid.UUID
    slug: str
    title: str
    description: str
    assessment_type: str
    time_limit_minutes: int
    question_count: int


class QuestionStudentOut(BaseModel):
    """Student-facing question DTO before submission. Never includes correct_answer."""

    id: uuid.UUID
    skill_id: uuid.UUID
    skill_name: str
    question_type: str
    prompt_markdown: str
    code_snippet: str | None
    options: list[str]
    difficulty: str
    sort_order: int


class AssessmentStartOut(BaseModel):
    attempt_id: uuid.UUID
    assessment_id: uuid.UUID
    title: str
    time_limit_minutes: int
    started_at: datetime
    questions: list[QuestionStudentOut]


class AnswerSubmissionItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    question_id: uuid.UUID
    selected_answer: str = Field(min_length=1, max_length=64)


class AttemptSubmitIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    responses: list[AnswerSubmissionItem] = Field(min_length=1, max_length=100)


class QuestionFeedbackOut(BaseModel):
    question_id: uuid.UUID
    skill_name: str
    submitted_answer: str
    correct_answer: str
    is_correct: bool
    explanation: str


class SkillMasteryOut(BaseModel):
    skill_id: uuid.UUID
    slug: str
    name: str
    category: str
    proficiency_score: int
    status: str
    dsa_topic_slug: str | None
    last_assessed_at: datetime


class AttemptSubmitOut(BaseModel):
    attempt_id: uuid.UUID
    score_percent: int
    correct_count: int
    total_questions: int
    submitted_at: datetime
    feedback: list[QuestionFeedbackOut]
    weak_skills: list[SkillMasteryOut]
    strong_skills: list[SkillMasteryOut]
    recommended_prerequisites: list[str]


class AttemptHistoryOut(BaseModel):
    attempt_id: uuid.UUID
    assessment_id: uuid.UUID
    assessment_title: str
    status: str
    score_percent: int | None
    started_at: datetime
    submitted_at: datetime | None


class SkillDnaProfileOut(BaseModel):
    overall_score: int | None
    assessed_count: int
    skills: list[SkillMasteryOut]
    weak_skills: list[SkillMasteryOut]
    developing_skills: list[SkillMasteryOut]
    strong_skills: list[SkillMasteryOut]
    recommended_prerequisites: list[str]
    attempt_history: list[AttemptHistoryOut]


class AdminQuestionCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    skill_id: uuid.UUID
    question_type: str = Field(
        pattern="^(MCQ|OUTPUT_PREDICTION|CONCEPTUAL|CODE_TRACING|ALGORITHM_SELECTION|PROBLEM_SOLVING)$"
    )
    prompt_markdown: str = Field(min_length=5, max_length=4000)
    code_snippet: str | None = Field(default=None, max_length=4000)
    options: list[str] = Field(min_length=2, max_length=6)
    correct_answer: str = Field(min_length=1, max_length=64)
    explanation: str = Field(default="", max_length=2000)
    difficulty: str = Field(default="MEDIUM", pattern="^(EASY|MEDIUM|HARD)$")


class AdminAssessmentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    slug: str = Field(min_length=2, max_length=80, pattern=r"^[a-z0-9-]+$")
    title: str = Field(min_length=3, max_length=160)
    description: str = Field(default="", max_length=2000)
    assessment_type: str = Field(default="DIAGNOSTIC", pattern="^(DIAGNOSTIC|TOPIC_CHECKPOINT)$")
    dsa_topic_id: uuid.UUID | None = None
    time_limit_minutes: int = Field(default=20, ge=5, le=180)
    is_published: bool = True
    questions: list[AdminQuestionCreate] = Field(min_length=1, max_length=50)
