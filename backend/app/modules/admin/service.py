import uuid
from collections import defaultdict

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.modules.admin.schemas import (
    AdminCareerTrackCreateIn,
    AdminCareerTrackUpdateIn,
    AdminLessonUpsertIn,
    AdminResourceCreateIn,
    AdminResourceOut,
    AdminUserOut,
    AnonymizedCohortAnalyticsOut,
    DepartmentCohortCountOut,
)
from app.modules.assessments.models import StudentSkillMastery
from app.modules.auth.models import Role, StudentProfile, User
from app.modules.auth.service import record_audit_event, revoke_all_user_sessions
from app.modules.competitive.models import PlatformAccount
from app.modules.dsa.models import DsaLesson, DsaResource, DsaTopic, StudentDsaProgress
from app.modules.roadmaps.models import CareerTrack


def list_admin_users(db: Session, limit: int = 50, offset: int = 0) -> list[AdminUserOut]:
    users = db.scalars(
        select(User)
        .options(joinedload(User.role))
        .where(User.deleted_at.is_(None))
        .order_by(User.created_at.desc())
        .limit(limit)
        .offset(offset)
    ).all()
    return [
        AdminUserOut(
            id=u.id,
            email=u.email,
            role=u.role.name,
            is_active=u.is_active,
            mfa_enabled=u.mfa_enabled,
            created_at=u.created_at,
        )
        for u in users
    ]


def update_user_active_status(
    db: Session,
    target_user_id: uuid.UUID,
    is_active: bool,
    admin_user_id: uuid.UUID,
    ip_address: str | None,
) -> AdminUserOut:
    target = db.scalar(
        select(User)
        .options(joinedload(User.role))
        .where(User.id == target_user_id, User.deleted_at.is_(None))
    )
    if target is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    if target.id == admin_user_id and not is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Administrators cannot deactivate their own account.",
        )

    target.is_active = is_active
    if not is_active:
        revoke_all_user_sessions(db, target.id)

    record_audit_event(
        db,
        event_type="admin.user_status_changed",
        actor_user_id=admin_user_id,
        target_type="user",
        target_id=str(target.id),
        ip_address=ip_address,
        details={"is_active": is_active},
    )
    db.commit()
    db.refresh(target)
    return AdminUserOut(
        id=target.id,
        email=target.email,
        role=target.role.name,
        is_active=target.is_active,
        mfa_enabled=target.mfa_enabled,
        created_at=target.created_at,
    )


def upsert_dsa_lesson(
    db: Session,
    payload: AdminLessonUpsertIn,
    admin_user_id: uuid.UUID,
    ip_address: str | None,
) -> dict[str, str]:
    topic = db.scalar(select(DsaTopic).where(DsaTopic.id == payload.topic_id))
    if topic is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="DSA topic not found.")

    lesson = db.scalar(select(DsaLesson).where(DsaLesson.topic_id == topic.id))
    if lesson is None:
        lesson = DsaLesson(
            topic_id=topic.id,
            title=payload.title.strip(),
            learning_objectives=payload.learning_objectives,
            analogy_md=payload.analogy_md.strip(),
            explanation_md=payload.explanation_md.strip(),
            visual_config={"steps": []},
            walkthrough_md=payload.walkthrough_md.strip(),
            pseudocode=payload.pseudocode,
            cpp_code=payload.cpp_code,
            time_complexity=payload.time_complexity.strip(),
            space_complexity=payload.space_complexity.strip(),
            edge_cases=payload.edge_cases,
            common_mistakes=payload.common_mistakes,
            checkpoint_questions=[],
            availability_status=payload.availability_status,
        )
        db.add(lesson)
    else:
        lesson.title = payload.title.strip()
        lesson.learning_objectives = payload.learning_objectives
        lesson.analogy_md = payload.analogy_md.strip()
        lesson.explanation_md = payload.explanation_md.strip()
        lesson.walkthrough_md = payload.walkthrough_md.strip()
        lesson.pseudocode = payload.pseudocode
        lesson.cpp_code = payload.cpp_code
        lesson.time_complexity = payload.time_complexity.strip()
        lesson.space_complexity = payload.space_complexity.strip()
        lesson.edge_cases = payload.edge_cases
        lesson.common_mistakes = payload.common_mistakes
        lesson.availability_status = payload.availability_status

    topic.availability_status = payload.availability_status
    db.flush()
    record_audit_event(
        db,
        event_type="admin.dsa_lesson_upserted",
        actor_user_id=admin_user_id,
        target_type="dsa_lesson",
        target_id=str(lesson.id),
        ip_address=ip_address,
        details={"topic_slug": topic.slug, "availability": payload.availability_status},
    )
    db.commit()
    return {"id": str(lesson.id), "topic_id": str(topic.id)}


def create_dsa_resource(
    db: Session,
    payload: AdminResourceCreateIn,
    admin_user_id: uuid.UUID,
    ip_address: str | None,
) -> AdminResourceOut:
    topic = db.scalar(select(DsaTopic).where(DsaTopic.id == payload.topic_id))
    if topic is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="DSA topic not found.")

    res = DsaResource(
        topic_id=topic.id,
        title=payload.title.strip(),
        resource_type=payload.resource_type,
        url=str(payload.url),
        source_name=payload.source_name.strip(),
        verification_status=payload.verification_status,
    )
    db.add(res)
    db.flush()
    record_audit_event(
        db,
        event_type="admin.dsa_resource_created",
        actor_user_id=admin_user_id,
        target_type="dsa_resource",
        target_id=str(res.id),
        ip_address=ip_address,
        details={"topic_slug": topic.slug},
    )
    db.commit()
    db.refresh(res)
    return AdminResourceOut(
        id=res.id,
        topic_id=res.topic_id,
        title=res.title,
        resource_type=res.resource_type,
        url=res.url,
        source_name=res.source_name,
        verification_status=res.verification_status,
        created_at=res.created_at,
    )


def list_dsa_resources(db: Session, limit: int = 50) -> list[AdminResourceOut]:
    rows = db.scalars(
        select(DsaResource).order_by(DsaResource.created_at.desc()).limit(limit)
    ).all()
    return [
        AdminResourceOut(
            id=r.id,
            topic_id=r.topic_id,
            title=r.title,
            resource_type=r.resource_type,
            url=r.url,
            source_name=r.source_name,
            verification_status=r.verification_status,
            created_at=r.created_at,
        )
        for r in rows
    ]


def admin_create_career_track(
    db: Session,
    payload: AdminCareerTrackCreateIn,
    admin_user_id: uuid.UUID,
    ip_address: str | None,
) -> CareerTrack:
    if db.scalar(select(CareerTrack).where(CareerTrack.slug == payload.slug)) is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Track slug exists.")
    track = CareerTrack(
        slug=payload.slug,
        title=payload.title.strip(),
        description=payload.description.strip(),
        suggested_hours_per_week=payload.suggested_hours_per_week,
        is_active=payload.is_active,
    )
    db.add(track)
    db.flush()
    record_audit_event(
        db,
        event_type="admin.career_track_created",
        actor_user_id=admin_user_id,
        target_type="career_track",
        target_id=str(track.id),
        ip_address=ip_address,
        details={"slug": track.slug},
    )
    db.commit()
    db.refresh(track)
    return track


def admin_update_career_track(
    db: Session,
    track_id: uuid.UUID,
    payload: AdminCareerTrackUpdateIn,
    admin_user_id: uuid.UUID,
    ip_address: str | None,
) -> CareerTrack:
    track = db.scalar(select(CareerTrack).where(CareerTrack.id == track_id))
    if track is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Career track not found.")
    for field, val in payload.model_dump(exclude_unset=True).items():
        setattr(track, field, val.strip() if isinstance(val, str) else val)
    record_audit_event(
        db,
        event_type="admin.career_track_updated",
        actor_user_id=admin_user_id,
        target_type="career_track",
        target_id=str(track.id),
        ip_address=ip_address,
    )
    db.commit()
    db.refresh(track)
    return track


def get_anonymized_cohort_analytics(db: Session) -> AnonymizedCohortAnalyticsOut:
    """Compute strictly anonymized aggregate statistics with zero PII."""
    student_role = db.scalar(select(Role).where(Role.name == "STUDENT"))
    students = (
        db.scalars(
            select(User).where(User.role_id == student_role.id, User.deleted_at.is_(None))
        ).all()
        if student_role
        else []
    )

    student_ids = {s.id for s in students}
    profiles = (
        db.scalars(select(StudentProfile).where(StudentProfile.user_id.in_(student_ids))).all()
        if student_ids
        else []
    )
    dept_counts: dict[str, int] = defaultdict(int)
    for p in profiles:
        dept = (p.department or "Unspecified").strip() or "Unspecified"
        dept_counts[dept] += 1

    skill_rows = db.scalars(select(StudentSkillMastery)).all()
    avg_skill = (
        round(sum(r.proficiency_score for r in skill_rows) / len(skill_rows))
        if skill_rows
        else None
    )

    dsa_rows = db.scalars(select(StudentDsaProgress)).all()
    mastered = sum(1 for r in dsa_rows if r.mastery_state == "MASTERED")
    in_progress = sum(
        1 for r in dsa_rows if r.mastery_state in {"LEARNING", "PRACTICING", "NEEDS_REVISION"}
    )

    cf_count = len(
        db.scalars(select(PlatformAccount).where(PlatformAccount.platform == "CODEFORCES")).all()
    )

    return AnonymizedCohortAnalyticsOut(
        total_students=len(students),
        active_students=sum(1 for s in students if s.is_active),
        verified_emails_count=sum(1 for s in students if s.email_verified_at is not None),
        average_skill_dna_score=avg_skill,
        dsa_mastered_records=mastered,
        dsa_learning_or_practicing_records=in_progress,
        linked_codeforces_accounts=cf_count,
        departments=[
            DepartmentCohortCountOut(department=d, student_count=c)
            for d, c in sorted(dept_counts.items())
        ],
    )
