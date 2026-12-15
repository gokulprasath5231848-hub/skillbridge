import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.auth.dependencies import get_current_user, require_csrf
from app.modules.auth.models import User, UserSession
from app.modules.dsa.schemas import (
    DsaCategoryOut,
    DsaCheckpointResultOut,
    DsaCheckpointSubmitIn,
    DsaLessonOut,
    DsaProblemAttemptIn,
    DsaProgressSummaryOut,
    DsaRevisionItemOut,
    DsaRoadmapOut,
    DsaTopicDetailOut,
    DsaTopicSummaryOut,
)
from app.modules.dsa.service import (
    get_dsa_progress_summary,
    get_dsa_roadmap,
    get_topic_detail,
    get_topic_lesson_and_problems,
    list_categories,
    list_revision_queue,
    list_topics,
    mark_lesson_progress,
    record_problem_attempt,
    submit_topic_checkpoint,
)

router = APIRouter(prefix="/dsa", tags=["dsa"])


@router.get("/categories", response_model=list[DsaCategoryOut])
def get_categories(
    _user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> list[DsaCategoryOut]:
    return list_categories(db)


@router.get("/topics", response_model=list[DsaTopicSummaryOut])
def get_topics(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    category_id: Annotated[uuid.UUID | None, Query()] = None,
    availability_status: Annotated[str | None, Query()] = None,
    search: Annotated[str | None, Query(max_length=100)] = None,
) -> list[DsaTopicSummaryOut]:
    return list_topics(
        db=db,
        user_id=user.id,
        category_id=category_id,
        availability_status=availability_status,
        search=search,
    )


@router.get("/topics/{topic_id}", response_model=DsaTopicDetailOut)
def get_topic(
    topic_id: uuid.UUID,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> DsaTopicDetailOut:
    return get_topic_detail(db=db, user_id=user.id, topic_id=topic_id)


@router.get("/roadmap", response_model=DsaRoadmapOut)
def get_roadmap(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> DsaRoadmapOut:
    return get_dsa_roadmap(db=db, user_id=user.id)


@router.get("/progress", response_model=DsaProgressSummaryOut)
def get_progress(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> DsaProgressSummaryOut:
    return get_dsa_progress_summary(db=db, user_id=user.id)


@router.get("/topics/{topic_id}/lessons", response_model=DsaLessonOut)
def get_topic_lessons(
    topic_id: uuid.UUID,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> DsaLessonOut:
    return get_topic_lesson_and_problems(db=db, user_id=user.id, topic_id=topic_id)


@router.post("/lessons/{lesson_id}/progress")
def complete_lesson(
    lesson_id: uuid.UUID,
    _csrf: Annotated[UserSession, Depends(require_csrf)],
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> dict[str, str]:
    return mark_lesson_progress(db=db, user_id=user.id, lesson_id=lesson_id)


@router.post("/problems/{problem_id}/attempt")
def log_problem_attempt(
    problem_id: uuid.UUID,
    payload: DsaProblemAttemptIn,
    _csrf: Annotated[UserSession, Depends(require_csrf)],
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> dict[str, str]:
    return record_problem_attempt(db=db, user_id=user.id, problem_id=problem_id, payload=payload)


@router.post("/topics/{topic_id}/checkpoint", response_model=DsaCheckpointResultOut)
def submit_checkpoint(
    topic_id: uuid.UUID,
    payload: DsaCheckpointSubmitIn,
    _csrf: Annotated[UserSession, Depends(require_csrf)],
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> DsaCheckpointResultOut:
    return submit_topic_checkpoint(db=db, user_id=user.id, topic_id=topic_id, payload=payload)


@router.get("/revision", response_model=list[DsaRevisionItemOut])
def get_revision_queue(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> list[DsaRevisionItemOut]:
    return list_revision_queue(db=db, user_id=user.id)
