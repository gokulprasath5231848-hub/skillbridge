import uuid
from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.admin.schemas import (
    AdminCareerTrackCreateIn,
    AdminCareerTrackUpdateIn,
    AdminLessonUpsertIn,
    AdminResourceCreateIn,
    AdminResourceOut,
    AdminUserOut,
    AnonymizedCohortAnalyticsOut,
    UserStatusUpdateIn,
)
from app.modules.admin.service import (
    admin_create_career_track,
    admin_update_career_track,
    create_dsa_resource,
    get_anonymized_cohort_analytics,
    list_admin_users,
    list_dsa_resources,
    update_user_active_status,
    upsert_dsa_lesson,
)
from app.modules.assessments.schemas import AdminAssessmentCreate, AssessmentSummaryOut
from app.modules.assessments.seed import seed_skill_dna
from app.modules.assessments.service import admin_create_assessment, list_published_assessments
from app.modules.auth.dependencies import require_admin_with_mfa, require_csrf
from app.modules.auth.models import AuditEvent, User, UserSession
from app.modules.auth.schemas import RoleUpdateRequest
from app.modules.auth.service import ensure_default_roles, record_audit_event
from app.modules.dsa.lessons_seed import seed_core_lessons
from app.modules.dsa.models import DsaCurriculumVersion
from app.modules.dsa.schemas import (
    AdminDsaTopicCreate,
    AdminDsaTopicUpdate,
    DsaCurriculumVersionOut,
)
from app.modules.dsa.seed import seed_dsa_curriculum
from app.modules.dsa.service import admin_create_topic, admin_update_topic
from app.modules.roadmaps.schemas import CareerTrackOut
from app.modules.roadmaps.seed import seed_career_tracks

router = APIRouter(prefix="/admin", tags=["admin"])


class AuditEventOut(BaseModel):
    id: uuid.UUID
    actor_user_id: uuid.UUID | None
    event_type: str
    target_type: str | None
    target_id: str | None
    ip_address: str | None
    details: dict[str, object]
    created_at: datetime


@router.get("/users", response_model=list[AdminUserOut])
def get_users(
    _admin_user: Annotated[User, Depends(require_admin_with_mfa)],
    db: Annotated[Session, Depends(get_db)],
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[AdminUserOut]:
    return list_admin_users(db, limit=limit, offset=offset)


@router.patch("/users/{user_id}/status", response_model=AdminUserOut)
def patch_user_status(
    user_id: uuid.UUID,
    payload: UserStatusUpdateIn,
    request: Request,
    _csrf: Annotated[UserSession, Depends(require_csrf)],
    admin_user: Annotated[User, Depends(require_admin_with_mfa)],
    db: Annotated[Session, Depends(get_db)],
) -> AdminUserOut:
    return update_user_active_status(
        db=db,
        target_user_id=user_id,
        is_active=payload.is_active,
        admin_user_id=admin_user.id,
        ip_address=request.client.host if request.client else None,
    )


@router.patch("/users/{user_id}/role", status_code=status.HTTP_200_OK)
def update_user_role(
    user_id: uuid.UUID,
    payload: RoleUpdateRequest,
    request: Request,
    _csrf: Annotated[UserSession, Depends(require_csrf)],
    admin_user: Annotated[User, Depends(require_admin_with_mfa)],
    db: Annotated[Session, Depends(get_db)],
) -> dict[str, str]:
    target = db.scalar(select(User).where(User.id == user_id, User.deleted_at.is_(None)))
    if target is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    roles = ensure_default_roles(db)
    new_role = roles.get(payload.role_name)
    if new_role is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid role.")

    old_role_name = target.role.name
    target.role_id = new_role.id
    record_audit_event(
        db,
        event_type="admin.role_changed",
        actor_user_id=admin_user.id,
        target_type="user",
        target_id=str(target.id),
        ip_address=request.client.host if request.client else None,
        details={"old_role": old_role_name, "new_role": new_role.name},
    )
    db.commit()
    return {"message": f"User role updated to {new_role.name}."}


@router.get("/audit-events", response_model=list[AuditEventOut])
def list_audit_events(
    _admin_user: Annotated[User, Depends(require_admin_with_mfa)],
    db: Annotated[Session, Depends(get_db)],
    event_type: Annotated[str | None, Query(max_length=64)] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[AuditEventOut]:
    stmt = select(AuditEvent).order_by(AuditEvent.created_at.desc())
    if event_type:
        stmt = stmt.where(AuditEvent.event_type == event_type)
    rows = db.scalars(stmt.limit(limit).offset(offset)).all()
    return [
        AuditEventOut(
            id=row.id,
            actor_user_id=row.actor_user_id,
            event_type=row.event_type,
            target_type=row.target_type,
            target_id=row.target_id,
            ip_address=row.ip_address,
            details=row.details,
            created_at=row.created_at,
        )
        for row in rows
    ]


@router.post("/dsa/seed", status_code=status.HTTP_200_OK)
def trigger_dsa_seed(
    _csrf: Annotated[UserSession, Depends(require_csrf)],
    _admin_user: Annotated[User, Depends(require_admin_with_mfa)],
    db: Annotated[Session, Depends(get_db)],
) -> dict[str, str]:
    seed_dsa_curriculum(db)
    seed_core_lessons(db)
    seed_skill_dna(db)
    seed_career_tracks(db)
    return {"message": "15-stage DSA, C++ lessons, Skill DNA, and Career Tracks seeded."}


@router.post("/dsa/topics", status_code=status.HTTP_201_CREATED)
def create_dsa_topic(
    payload: AdminDsaTopicCreate,
    request: Request,
    _csrf: Annotated[UserSession, Depends(require_csrf)],
    admin_user: Annotated[User, Depends(require_admin_with_mfa)],
    db: Annotated[Session, Depends(get_db)],
) -> dict[str, str]:
    topic = admin_create_topic(
        db=db,
        payload=payload,
        admin_user_id=admin_user.id,
        ip_address=request.client.host if request.client else None,
    )
    return {"id": str(topic.id), "slug": topic.slug}


@router.patch("/dsa/topics/{topic_id}", status_code=status.HTTP_200_OK)
def update_dsa_topic(
    topic_id: uuid.UUID,
    payload: AdminDsaTopicUpdate,
    request: Request,
    _csrf: Annotated[UserSession, Depends(require_csrf)],
    admin_user: Annotated[User, Depends(require_admin_with_mfa)],
    db: Annotated[Session, Depends(get_db)],
) -> dict[str, object]:
    topic = admin_update_topic(
        db=db,
        topic_id=topic_id,
        payload=payload,
        admin_user_id=admin_user.id,
        ip_address=request.client.host if request.client else None,
    )
    return {"id": str(topic.id), "slug": topic.slug, "version": topic.version}


@router.post("/dsa/lessons", status_code=status.HTTP_200_OK)
def upsert_lesson(
    payload: AdminLessonUpsertIn,
    request: Request,
    _csrf: Annotated[UserSession, Depends(require_csrf)],
    admin_user: Annotated[User, Depends(require_admin_with_mfa)],
    db: Annotated[Session, Depends(get_db)],
) -> dict[str, str]:
    return upsert_dsa_lesson(
        db=db,
        payload=payload,
        admin_user_id=admin_user.id,
        ip_address=request.client.host if request.client else None,
    )


@router.get("/dsa/resources", response_model=list[AdminResourceOut])
def get_resources(
    _admin_user: Annotated[User, Depends(require_admin_with_mfa)],
    db: Annotated[Session, Depends(get_db)],
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
) -> list[AdminResourceOut]:
    return list_dsa_resources(db, limit=limit)


@router.post("/dsa/resources", response_model=AdminResourceOut, status_code=status.HTTP_201_CREATED)
def add_resource(
    payload: AdminResourceCreateIn,
    request: Request,
    _csrf: Annotated[UserSession, Depends(require_csrf)],
    admin_user: Annotated[User, Depends(require_admin_with_mfa)],
    db: Annotated[Session, Depends(get_db)],
) -> AdminResourceOut:
    return create_dsa_resource(
        db=db,
        payload=payload,
        admin_user_id=admin_user.id,
        ip_address=request.client.host if request.client else None,
    )


@router.get("/dsa/versions", response_model=list[DsaCurriculumVersionOut])
def list_curriculum_versions(
    _admin_user: Annotated[User, Depends(require_admin_with_mfa)],
    db: Annotated[Session, Depends(get_db)],
    limit: Annotated[int, Query(ge=1, le=100)] = 30,
) -> list[DsaCurriculumVersionOut]:
    rows = db.scalars(
        select(DsaCurriculumVersion).order_by(DsaCurriculumVersion.created_at.desc()).limit(limit)
    ).all()
    return [
        DsaCurriculumVersionOut(
            id=row.id,
            changed_by=row.changed_by,
            change_summary=row.change_summary,
            created_at=row.created_at,
        )
        for row in rows
    ]


@router.get("/assessments", response_model=list[AssessmentSummaryOut])
def get_admin_assessments(
    _admin_user: Annotated[User, Depends(require_admin_with_mfa)],
    db: Annotated[Session, Depends(get_db)],
) -> list[AssessmentSummaryOut]:
    return list_published_assessments(db)


@router.post("/assessments", status_code=status.HTTP_201_CREATED)
def create_assessment(
    payload: AdminAssessmentCreate,
    request: Request,
    _csrf: Annotated[UserSession, Depends(require_csrf)],
    admin_user: Annotated[User, Depends(require_admin_with_mfa)],
    db: Annotated[Session, Depends(get_db)],
) -> dict[str, str]:
    assessment = admin_create_assessment(
        db=db,
        payload=payload,
        admin_user_id=admin_user.id,
        ip_address=request.client.host if request.client else None,
    )
    return {"id": str(assessment.id), "slug": assessment.slug}


@router.post("/career-tracks", response_model=CareerTrackOut, status_code=status.HTTP_201_CREATED)
def create_career_track(
    payload: AdminCareerTrackCreateIn,
    request: Request,
    _csrf: Annotated[UserSession, Depends(require_csrf)],
    admin_user: Annotated[User, Depends(require_admin_with_mfa)],
    db: Annotated[Session, Depends(get_db)],
) -> CareerTrackOut:
    t = admin_create_career_track(
        db=db,
        payload=payload,
        admin_user_id=admin_user.id,
        ip_address=request.client.host if request.client else None,
    )
    return CareerTrackOut(
        id=t.id,
        slug=t.slug,
        title=t.title,
        description=t.description,
        suggested_hours_per_week=t.suggested_hours_per_week,
        is_active=t.is_active,
    )


@router.patch("/career-tracks/{track_id}", response_model=CareerTrackOut)
def update_career_track(
    track_id: uuid.UUID,
    payload: AdminCareerTrackUpdateIn,
    request: Request,
    _csrf: Annotated[UserSession, Depends(require_csrf)],
    admin_user: Annotated[User, Depends(require_admin_with_mfa)],
    db: Annotated[Session, Depends(get_db)],
) -> CareerTrackOut:
    t = admin_update_career_track(
        db=db,
        track_id=track_id,
        payload=payload,
        admin_user_id=admin_user.id,
        ip_address=request.client.host if request.client else None,
    )
    return CareerTrackOut(
        id=t.id,
        slug=t.slug,
        title=t.title,
        description=t.description,
        suggested_hours_per_week=t.suggested_hours_per_week,
        is_active=t.is_active,
    )


@router.get("/analytics/cohort", response_model=AnonymizedCohortAnalyticsOut)
def cohort_analytics(
    _admin_user: Annotated[User, Depends(require_admin_with_mfa)],
    db: Annotated[Session, Depends(get_db)],
) -> AnonymizedCohortAnalyticsOut:
    return get_anonymized_cohort_analytics(db)
