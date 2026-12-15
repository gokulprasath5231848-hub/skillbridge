import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class StrictAdminModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class AdminUserOut(BaseModel):
    id: uuid.UUID
    email: str
    role: str
    is_active: bool
    mfa_enabled: bool
    created_at: datetime


class UserStatusUpdateIn(StrictAdminModel):
    is_active: bool


class AdminLessonUpsertIn(StrictAdminModel):
    topic_id: uuid.UUID
    title: str = Field(min_length=3, max_length=160)
    learning_objectives: list[str] = Field(default_factory=list)
    analogy_md: str = Field(min_length=3, max_length=4000)
    explanation_md: str = Field(min_length=3, max_length=8000)
    walkthrough_md: str = Field(min_length=3, max_length=8000)
    pseudocode: str = Field(min_length=3, max_length=4000)
    cpp_code: str = Field(min_length=3, max_length=8000)
    time_complexity: str = Field(min_length=2, max_length=64)
    space_complexity: str = Field(min_length=2, max_length=64)
    edge_cases: list[str] = Field(default_factory=list)
    common_mistakes: list[str] = Field(default_factory=list)
    availability_status: str = Field(
        default="AVAILABLE", pattern="^(PLANNED|DRAFT|AVAILABLE|REVIEWED)$"
    )


class AdminResourceCreateIn(StrictAdminModel):
    topic_id: uuid.UUID
    title: str = Field(min_length=2, max_length=160)
    resource_type: str = Field(default="ARTICLE", pattern="^(ARTICLE|VIDEO|DOC|BOOK)$")
    url: HttpUrl
    source_name: str = Field(min_length=2, max_length=80)
    verification_status: str = Field(default="VERIFIED", pattern="^(PENDING|VERIFIED)$")


class AdminResourceOut(BaseModel):
    id: uuid.UUID
    topic_id: uuid.UUID
    title: str
    resource_type: str
    url: str
    source_name: str
    verification_status: str
    created_at: datetime


class AdminCareerTrackCreateIn(StrictAdminModel):
    slug: str = Field(min_length=2, max_length=80, pattern=r"^[a-z0-9-]+$")
    title: str = Field(min_length=3, max_length=120)
    description: str = Field(default="", max_length=2000)
    suggested_hours_per_week: int = Field(default=10, ge=1, le=80)
    is_active: bool = True


class AdminCareerTrackUpdateIn(StrictAdminModel):
    title: str | None = Field(default=None, min_length=3, max_length=120)
    description: str | None = Field(default=None, max_length=2000)
    suggested_hours_per_week: int | None = Field(default=None, ge=1, le=80)
    is_active: bool | None = None


class DepartmentCohortCountOut(BaseModel):
    department: str
    student_count: int


class AnonymizedCohortAnalyticsOut(BaseModel):
    """Strictly aggregated cohort statistics containing zero student PII."""

    total_students: int
    active_students: int
    verified_emails_count: int
    average_skill_dna_score: int | None
    dsa_mastered_records: int
    dsa_learning_or_practicing_records: int
    linked_codeforces_accounts: int
    departments: list[DepartmentCohortCountOut]
