import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DsaCategoryOut(BaseModel):
    id: uuid.UUID
    stage_number: int
    slug: str
    title: str
    description: str
    topic_count: int = 0


class DsaTopicSummaryOut(BaseModel):
    id: uuid.UUID
    category_id: uuid.UUID
    stage_number: int
    parent_topic_id: uuid.UUID | None
    slug: str
    title: str
    difficulty: str
    availability_status: str
    sort_order: int
    prerequisite_ids: list[uuid.UUID]
    is_unlocked: bool
    mastery_state: str


class DsaTopicDetailOut(DsaTopicSummaryOut):
    summary: str
    version: int
    prerequisites: list["DsaPrerequisiteRefOut"]
    dependents: list["DsaPrerequisiteRefOut"]


class DsaPrerequisiteRefOut(BaseModel):
    id: uuid.UUID
    slug: str
    title: str
    availability_status: str
    mastery_state: str


class DsaRoadmapNodeOut(BaseModel):
    id: uuid.UUID
    slug: str
    title: str
    stage_number: int
    availability_status: str
    is_unlocked: bool
    mastery_state: str


class DsaRoadmapEdgeOut(BaseModel):
    source_id: uuid.UUID
    target_id: uuid.UUID


class DsaRoadmapOut(BaseModel):
    nodes: list[DsaRoadmapNodeOut]
    edges: list[DsaRoadmapEdgeOut]


class DsaProgressSummaryOut(BaseModel):
    total_topics: int
    available_topics: int
    mastered_count: int
    practicing_count: int
    learning_count: int
    needs_revision_count: int


class AdminDsaTopicCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category_id: uuid.UUID
    parent_topic_id: uuid.UUID | None = None
    slug: str = Field(min_length=2, max_length=100, pattern=r"^[a-z0-9-]+$")
    title: str = Field(min_length=2, max_length=160)
    summary: str = Field(default="", max_length=2000)
    difficulty: str = Field(default="MEDIUM", pattern="^(FUNDAMENTAL|EASY|MEDIUM|HARD)$")
    availability_status: str = Field(
        default="PLANNED", pattern="^(PLANNED|DRAFT|AVAILABLE|REVIEWED)$"
    )
    sort_order: int = Field(default=0, ge=0, le=1000)
    prerequisite_ids: list[uuid.UUID] = Field(default_factory=list)


class AdminDsaTopicUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(default=None, min_length=2, max_length=160)
    summary: str | None = Field(default=None, max_length=2000)
    difficulty: str | None = Field(default=None, pattern="^(FUNDAMENTAL|EASY|MEDIUM|HARD)$")
    availability_status: str | None = Field(
        default=None, pattern="^(PLANNED|DRAFT|AVAILABLE|REVIEWED)$"
    )
    sort_order: int | None = Field(default=None, ge=0, le=1000)
    prerequisite_ids: list[uuid.UUID] | None = None


class DsaCurriculumVersionOut(BaseModel):
    id: uuid.UUID
    changed_by: uuid.UUID | None
    change_summary: str
    created_at: datetime


class CheckpointQuestionOut(BaseModel):
    index: int
    prompt: str
    options: list[str]


class DsaProblemOut(BaseModel):
    id: uuid.UUID
    slug: str
    title: str
    difficulty: str
    pattern: str
    learning_objective: str
    source_platform: str
    external_url: str | None
    verification_status: str
    user_status: str | None = None
    user_notes: str = ""


class DsaLessonOut(BaseModel):
    id: uuid.UUID
    topic_id: uuid.UUID
    title: str
    learning_objectives: list[str]
    analogy_md: str
    explanation_md: str
    visual_config: dict[str, object]
    walkthrough_md: str
    pseudocode: str
    cpp_code: str
    time_complexity: str
    space_complexity: str
    edge_cases: list[str]
    common_mistakes: list[str]
    checkpoint_questions: list[CheckpointQuestionOut]
    availability_status: str
    problems: list[DsaProblemOut]


class DsaProblemAttemptIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: str = Field(pattern="^(ATTEMPTED|SOLVED|NEEDS_REVIEW)$")
    notes: str = Field(default="", max_length=2000)


class DsaCheckpointSubmitIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    answers: list[int] = Field(min_length=1, max_length=20)


class CheckpointQuestionResultOut(BaseModel):
    index: int
    selected_index: int
    correct_index: int
    is_correct: bool
    explanation: str


class DsaCheckpointResultOut(BaseModel):
    score_percent: int
    passed: bool
    mastery_state: str
    next_review_at: datetime
    results: list[CheckpointQuestionResultOut]


class DsaRevisionItemOut(BaseModel):
    topic_id: uuid.UUID
    topic_title: str
    mastery_state: str
    due_at: datetime
    interval_days: int
    last_reviewed_at: datetime | None
