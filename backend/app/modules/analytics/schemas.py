from datetime import date, datetime

from pydantic import BaseModel

from app.modules.competitive.schemas import (
    CodingGoalOut,
    PlatformCardOut,
    RatingPointOut,
)
from app.modules.roadmaps.schemas import DailyMissionOut, WeeklyAnalyticsOut


class ActivityHeatmapCellOut(BaseModel):
    activity_date: date
    count: int


class StageMasteryStatOut(BaseModel):
    stage_number: int
    title: str
    total_topics: int
    mastered_topics: int
    learning_or_practicing: int


class DashboardAnalyticsOut(BaseModel):
    student_name: str
    career_goal: str
    overall_skill_dna_score: int | None
    recommended_next_topic_id: str | None
    recommended_next_topic_title: str | None
    weekly_progress: WeeklyAnalyticsOut
    today_missions: list[DailyMissionOut]
    stage_mastery: list[StageMasteryStatOut]
    platform_cards: list[PlatformCardOut]
    rating_series: list[RatingPointOut]
    activity_heatmap: list[ActivityHeatmapCellOut]
    coding_goals: list[CodingGoalOut]
    skill_gap_recommendations: list[str]
    data_sources_note: str
    generated_at: datetime
