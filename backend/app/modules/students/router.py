from typing import Annotated

from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.auth.dependencies import (
    get_current_session,
    get_current_user,
    require_csrf,
)
from app.modules.auth.models import StudentProfile, User, UserSession
from app.modules.auth.schemas import ProfileUpdateRequest, StudentProfileOut, UserMeOut
from app.modules.auth.service import record_audit_event

router = APIRouter(prefix="/users", tags=["students"])


def _to_user_me_out(user: User, profile: StudentProfile | None, mfa_verified: bool) -> UserMeOut:
    profile_out = None
    if profile is not None:
        profile_out = StudentProfileOut(
            full_name=profile.full_name,
            department=profile.department,
            academic_year=profile.academic_year,
            semester=profile.semester,
            preferred_language=profile.preferred_language,
            career_interest=profile.career_interest,
            weekly_study_hours=profile.weekly_study_hours,
            learning_preferences=profile.learning_preferences,
            privacy_settings=profile.privacy_settings,
        )
    return UserMeOut(
        id=user.id,
        email=user.email,
        role=user.role.name,
        is_active=user.is_active,
        email_verified_at=user.email_verified_at,
        mfa_enabled=user.mfa_enabled,
        mfa_verified=mfa_verified,
        profile=profile_out,
    )


@router.get("/me", response_model=UserMeOut)
def get_me(
    session: Annotated[UserSession, Depends(get_current_session)],
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> UserMeOut:
    profile = db.scalar(select(StudentProfile).where(StudentProfile.user_id == user.id))
    return _to_user_me_out(user, profile, session.mfa_verified)


@router.patch("/me", response_model=UserMeOut)
def update_me(
    payload: ProfileUpdateRequest,
    request: Request,
    session: Annotated[UserSession, Depends(require_csrf)],
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> UserMeOut:
    profile = db.scalar(select(StudentProfile).where(StudentProfile.user_id == user.id))
    if profile is None:
        profile = StudentProfile(user_id=user.id, full_name=user.email.split("@")[0])
        db.add(profile)

    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        if isinstance(value, str):
            value = value.strip()
        setattr(profile, field, value)

    record_audit_event(
        db,
        event_type="student.profile_updated",
        actor_user_id=user.id,
        target_type="student_profile",
        target_id=str(user.id),
        ip_address=request.client.host if request.client else None,
        details={"updated_fields": sorted(updates.keys())},
    )
    db.commit()
    db.refresh(profile)
    return _to_user_me_out(user, profile, session.mfa_verified)
