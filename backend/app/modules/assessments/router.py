import uuid
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.assessments.schemas import (
    AssessmentStartOut,
    AssessmentSummaryOut,
    AttemptSubmitIn,
    AttemptSubmitOut,
    SkillDnaProfileOut,
)
from app.modules.assessments.service import (
    get_assessment_summary,
    get_student_skill_dna,
    list_published_assessments,
    start_assessment_attempt,
    submit_assessment_attempt,
)
from app.modules.auth.dependencies import get_current_user, require_csrf
from app.modules.auth.models import User, UserSession

router = APIRouter(tags=["assessments"])


@router.get("/assessments", response_model=list[AssessmentSummaryOut])
def list_assessments(
    _user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> list[AssessmentSummaryOut]:
    return list_published_assessments(db)


@router.get("/assessments/{assessment_id}", response_model=AssessmentSummaryOut)
def get_assessment(
    assessment_id: uuid.UUID,
    _user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> AssessmentSummaryOut:
    return get_assessment_summary(db, assessment_id)


@router.post("/assessments/{assessment_id}/start", response_model=AssessmentStartOut)
def start_assessment(
    assessment_id: uuid.UUID,
    _csrf: Annotated[UserSession, Depends(require_csrf)],
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> AssessmentStartOut:
    return start_assessment_attempt(db, user.id, assessment_id)


@router.post("/attempts/{attempt_id}/submit", response_model=AttemptSubmitOut)
def submit_attempt(
    attempt_id: uuid.UUID,
    payload: AttemptSubmitIn,
    _csrf: Annotated[UserSession, Depends(require_csrf)],
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> AttemptSubmitOut:
    return submit_assessment_attempt(db, user.id, attempt_id, payload)


@router.get("/skills/me", response_model=SkillDnaProfileOut)
def get_my_skills(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SkillDnaProfileOut:
    return get_student_skill_dna(db, user.id)
