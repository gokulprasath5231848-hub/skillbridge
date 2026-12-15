import uuid
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class CareerTrackOut(BaseModel):
    id: uuid.UUID
    slug: str
    title: str
    description: str
    suggested_hours_per_week: int
    is_active: bool


class RoadmapEnrollIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    track_slug: str = Field(min_length=2, max_length=80)


class RoadmapItemOut(BaseModel):
    id: uuid.UUID
    dsa_topic_id: uuid.UUID
    topic_slug: str
    topic_title: str
    stage_number: int
    sequence_order: int
    status: str
    mastery_state: str
    is_weak_skill_gap: bool


class RoadmapMeOut(BaseModel):
    enrollment_id: uuid.UUID
    track_slug: str
    track_title: str
    total_items: int
    completed_items: int
    recommended_next: RoadmapItemOut | None
    items: list[RoadmapItemOut]


class DailyMissionOut(BaseModel):
    id: uuid.UUID
    mission_date: date
    mission_type: str
    target_id: uuid.UUID
    title: str
    estimated_minutes: int
    status: str


class DailyMissionsTodayOut(BaseModel):
    mission_date: date
    daily_budget_minutes: int
    planned_minutes: int
    missions: list[DailyMissionOut]


class MissionCompleteIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    actual_minutes: int = Field(ge=1, le=240)


class WeeklyAnalyticsOut(BaseModel):
    weekly_target_minutes: int
    completed_minutes: int
    missions_completed: int
    missions_total: int
    streak_days: int
    completion_rate_percent: int
    last_completed_at: datetime | None
