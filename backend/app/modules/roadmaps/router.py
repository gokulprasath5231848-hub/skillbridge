import uuid
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.auth.dependencies import get_current_user, require_csrf
from app.modules.auth.models import User, UserSession
from app.modules.roadmaps.schemas import (
    CareerTrackOut,
    DailyMissionOut,
    DailyMissionsTodayOut,
    MissionCompleteIn,
    RoadmapEnrollIn,
    RoadmapMeOut,
    WeeklyAnalyticsOut,
)
from app.modules.roadmaps.service import (
    complete_daily_mission,
    enroll_and_generate_roadmap,
    get_my_roadmap,
    get_or_generate_today_missions,
    get_weekly_analytics,
    list_career_tracks,
    reschedule_daily_mission,
)

router = APIRouter(tags=["roadmaps-and-missions"])


@router.get("/roadmaps/tracks", response_model=list[CareerTrackOut])
def get_tracks(
    _user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> list[CareerTrackOut]:
    return list_career_tracks(db)


@router.post("/roadmaps/enroll", response_model=RoadmapMeOut)
def enroll_track(
    payload: RoadmapEnrollIn,
    _csrf: Annotated[UserSession, Depends(require_csrf)],
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> RoadmapMeOut:
    return enroll_and_generate_roadmap(db, user.id, payload.track_slug)


@router.get("/roadmaps/me", response_model=RoadmapMeOut)
def my_roadmap(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> RoadmapMeOut:
    return get_my_roadmap(db, user.id)


@router.get("/missions/today", response_model=DailyMissionsTodayOut)
def missions_today(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> DailyMissionsTodayOut:
    return get_or_generate_today_missions(db, user.id)


@router.post("/missions/{mission_id}/complete", response_model=DailyMissionOut)
def complete_mission(
    mission_id: uuid.UUID,
    payload: MissionCompleteIn,
    _csrf: Annotated[UserSession, Depends(require_csrf)],
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> DailyMissionOut:
    return complete_daily_mission(db, user.id, mission_id, payload)


@router.post("/missions/{mission_id}/reschedule", response_model=DailyMissionOut)
def reschedule_mission(
    mission_id: uuid.UUID,
    _csrf: Annotated[UserSession, Depends(require_csrf)],
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> DailyMissionOut:
    return reschedule_daily_mission(db, user.id, mission_id)


@router.get("/analytics/weekly", response_model=WeeklyAnalyticsOut)
def weekly_analytics(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> WeeklyAnalyticsOut:
    return get_weekly_analytics(db, user.id)
