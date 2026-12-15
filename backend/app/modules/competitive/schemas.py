import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class SupportedPlatformOut(BaseModel):
    platform: str
    display_name: str
    supports_auto_sync: bool
    verification_method: str
    notes: str


class PlatformConnectIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    platform: str = Field(pattern="^(CODEFORCES|HACKERRANK|CODECHEF)$")
    handle: str = Field(min_length=1, max_length=64, pattern=r"^[A-Za-z0-9_.-]{1,64}$")


class PlatformAccountOut(BaseModel):
    id: uuid.UUID
    platform: str
    handle: str
    profile_url: str
    verification_method: str
    sync_status: str
    last_synced_at: datetime | None


class ManualEvidenceIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    platform: str = Field(pattern="^(HACKERRANK|CODECHEF)$")
    title: str = Field(min_length=2, max_length=160)
    category: str = Field(default="BADGE", pattern="^(BADGE|CERTIFICATION|RATING|CONTEST)$")
    evidence_url: HttpUrl | None = None
    reported_rating: int | None = Field(default=None, ge=0, le=5000)
    problems_solved: int | None = Field(default=None, ge=0, le=50000)


class PlatformCardOut(BaseModel):
    platform: str
    connected: bool
    account_id: uuid.UUID | None
    handle: str | None
    profile_url: str | None
    verification_method: str | None
    sync_status: str | None
    last_synced_at: datetime | None
    current_rating: int | None
    max_rating: int | None
    rank_label: str | None
    problems_solved_count: int
    source_type: str | None


class TopicSignalOut(BaseModel):
    tag: str
    total_attempts: int
    accepted_count: int
    acceptance_rate_percent: int


class CodingIntelligenceOut(BaseModel):
    frequently_practiced: list[TopicSignalOut]
    weak_topic_signals: list[TopicSignalOut]
    total_submissions_analyzed: int
    disclaimer: str


class AchievementOut(BaseModel):
    id: uuid.UUID
    platform: str
    title: str
    category: str
    evidence_url: str | None
    verification_status: str
    issued_at: datetime


class CodingGoalIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    platform: str = Field(pattern="^(CODEFORCES|HACKERRANK|CODECHEF|GENERAL)$")
    title: str = Field(min_length=3, max_length=160)
    target_value: int = Field(ge=1, le=100000)


class CodingGoalOut(BaseModel):
    id: uuid.UUID
    platform: str
    title: str
    target_value: int
    current_value: int
    status: str


class CompetitiveSummaryOut(BaseModel):
    platform_cards: list[PlatformCardOut]
    intelligence: CodingIntelligenceOut
    achievements: list[AchievementOut]
    goals: list[CodingGoalOut]


class ContestHistoryOut(BaseModel):
    platform: str
    contest_name: str
    rank: int | None
    old_rating: int | None
    new_rating: int | None
    contest_date: datetime


class RatingPointOut(BaseModel):
    platform: str
    rating: int
    recorded_at: datetime


class CompetitiveHistoryOut(BaseModel):
    rating_series: list[RatingPointOut]
    contests: list[ContestHistoryOut]
