import uuid
from datetime import UTC, datetime, timedelta

from fastapi import HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.modules.assessments.models import Assessment, Skill, StudentSkillMastery
from app.modules.auth.models import StudentProfile
from app.modules.dsa.dag import topological_sort
from app.modules.dsa.models import (
    DsaCategory,
    DsaProblem,
    DsaTopic,
    DsaTopicPrerequisite,
    StudentDsaProgress,
    StudentDsaReview,
)
from app.modules.roadmaps.models import (
    CareerTrack,
    CareerTrackSkill,
    DailyMission,
    MissionCompletion,
    RoadmapEnrollment,
    RoadmapItem,
)
from app.modules.roadmaps.schemas import (
    CareerTrackOut,
    DailyMissionOut,
    DailyMissionsTodayOut,
    MissionCompleteIn,
    RoadmapItemOut,
    RoadmapMeOut,
    WeeklyAnalyticsOut,
)


def compute_daily_budget_minutes(weekly_study_hours: int) -> int:
    """Convert weekly study hours into a realistic daily budget (20..120 min/day)."""
    raw = round((max(weekly_study_hours, 1) * 60) / 7)
    return max(20, min(120, raw))


def list_career_tracks(db: Session) -> list[CareerTrackOut]:
    tracks = db.scalars(select(CareerTrack).order_by(CareerTrack.is_active.desc())).all()
    return [
        CareerTrackOut(
            id=t.id,
            slug=t.slug,
            title=t.title,
            description=t.description,
            suggested_hours_per_week=t.suggested_hours_per_week,
            is_active=t.is_active,
        )
        for t in tracks
    ]


def _weak_topic_slugs(db: Session, user_id: uuid.UUID) -> set[str]:
    rows = db.execute(
        select(StudentSkillMastery, Skill)
        .join(Skill, Skill.id == StudentSkillMastery.skill_id)
        .where(
            StudentSkillMastery.user_id == user_id,
            StudentSkillMastery.status == "WEAK",
        )
    ).all()
    return {sk.dsa_topic_slug for _, sk in rows if sk.dsa_topic_slug}


def enroll_and_generate_roadmap(
    db: Session,
    user_id: uuid.UUID,
    track_slug: str,
) -> RoadmapMeOut:
    track = db.scalar(select(CareerTrack).where(CareerTrack.slug == track_slug))
    if track is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Career track not found.")

    db.execute(
        update(RoadmapEnrollment)
        .where(RoadmapEnrollment.user_id == user_id, RoadmapEnrollment.status == "ACTIVE")
        .values(status="PAUSED")
    )

    enrollment = RoadmapEnrollment(user_id=user_id, track_id=track.id, status="ACTIVE")
    db.add(enrollment)
    db.flush()

    track_links = db.scalars(
        select(CareerTrackSkill)
        .where(CareerTrackSkill.track_id == track.id)
        .order_by(CareerTrackSkill.priority_order.asc())
    ).all()
    topic_ids = [str(link.dsa_topic_id) for link in track_links if link.dsa_topic_id]
    if not topic_ids:
        cats = {c.id: c.stage_number for c in db.scalars(select(DsaCategory)).all()}
        all_t = db.scalars(select(DsaTopic)).all()
        topic_ids = [str(t.id) for t in all_t if cats.get(t.category_id, 99) <= 6]

    edges = [
        (str(e.prerequisite_topic_id), str(e.topic_id))
        for e in db.scalars(select(DsaTopicPrerequisite)).all()
    ]
    ordered_ids = topological_sort(topic_ids, edges)

    progress_map = {
        p.topic_id: p.mastery_state
        for p in db.scalars(
            select(StudentDsaProgress).where(StudentDsaProgress.user_id == user_id)
        ).all()
    }
    prereq_map: dict[uuid.UUID, list[uuid.UUID]] = {}
    for pre, tgt in edges:
        prereq_map.setdefault(uuid.UUID(tgt), []).append(uuid.UUID(pre))

    now = datetime.now(UTC)
    for seq, tid_str in enumerate(ordered_ids, start=1):
        tid = uuid.UUID(tid_str)
        m_state = progress_map.get(tid, "NOT_STARTED")
        prereqs = prereq_map.get(tid, [])
        unlocked = all(progress_map.get(p) == "MASTERED" for p in prereqs)
        if m_state == "MASTERED":
            item_status = "COMPLETED"
        elif unlocked:
            item_status = "UNLOCKED"
        else:
            item_status = "LOCKED"

        db.add(
            RoadmapItem(
                enrollment_id=enrollment.id,
                dsa_topic_id=tid,
                sequence_order=seq,
                status=item_status,
                unlocked_at=now if item_status in {"UNLOCKED", "COMPLETED"} else None,
            )
        )

    db.commit()
    return get_my_roadmap(db, user_id)


def get_my_roadmap(db: Session, user_id: uuid.UUID) -> RoadmapMeOut:
    enrollment = db.scalar(
        select(RoadmapEnrollment)
        .where(RoadmapEnrollment.user_id == user_id, RoadmapEnrollment.status == "ACTIVE")
        .order_by(RoadmapEnrollment.created_at.desc())
    )
    if enrollment is None:
        return enroll_and_generate_roadmap(db, user_id, "software-engineer")

    track = db.scalar(select(CareerTrack).where(CareerTrack.id == enrollment.track_id))
    cats = {c.id: c.stage_number for c in db.scalars(select(DsaCategory)).all()}
    topics = {t.id: t for t in db.scalars(select(DsaTopic)).all()}
    progress_map = {
        p.topic_id: p.mastery_state
        for p in db.scalars(
            select(StudentDsaProgress).where(StudentDsaProgress.user_id == user_id)
        ).all()
    }
    weak_slugs = _weak_topic_slugs(db, user_id)
    prereq_map: dict[uuid.UUID, list[uuid.UUID]] = {}
    for edge in db.scalars(select(DsaTopicPrerequisite)).all():
        prereq_map.setdefault(edge.topic_id, []).append(edge.prerequisite_topic_id)

    rows = db.scalars(
        select(RoadmapItem)
        .where(RoadmapItem.enrollment_id == enrollment.id)
        .order_by(RoadmapItem.sequence_order.asc())
    ).all()

    items_out: list[RoadmapItemOut] = []
    completed_count = 0
    for row in rows:
        t = topics.get(row.dsa_topic_id)
        if t is None:
            continue
        m_state = progress_map.get(t.id, "NOT_STARTED")
        unlocked = all(progress_map.get(pid) == "MASTERED" for pid in prereq_map.get(t.id, []))
        if m_state == "MASTERED":
            row.status = "COMPLETED"
            completed_count += 1
        elif unlocked:
            row.status = "UNLOCKED"
        else:
            row.status = "LOCKED"

        items_out.append(
            RoadmapItemOut(
                id=row.id,
                dsa_topic_id=t.id,
                topic_slug=t.slug,
                topic_title=t.title,
                stage_number=cats.get(t.category_id, 0),
                sequence_order=row.sequence_order,
                status=row.status,
                mastery_state=m_state,
                is_weak_skill_gap=t.slug in weak_slugs,
            )
        )
    db.commit()

    unlocked_items = [i for i in items_out if i.status == "UNLOCKED"]
    weak_unlocked = [i for i in unlocked_items if i.is_weak_skill_gap]
    recommended_next = (
        weak_unlocked[0] if weak_unlocked else (unlocked_items[0] if unlocked_items else None)
    )

    return RoadmapMeOut(
        enrollment_id=enrollment.id,
        track_slug=track.slug if track else "software-engineer",
        track_title=track.title if track else "Software Engineer",
        total_items=len(items_out),
        completed_items=completed_count,
        recommended_next=recommended_next,
        items=items_out,
    )


def get_or_generate_today_missions(db: Session, user_id: uuid.UUID) -> DailyMissionsTodayOut:
    today = datetime.now(UTC).date()
    profile = db.scalar(select(StudentProfile).where(StudentProfile.user_id == user_id))
    weekly_hours = profile.weekly_study_hours if profile else 10
    budget = compute_daily_budget_minutes(weekly_hours)

    existing = db.scalars(
        select(DailyMission)
        .where(DailyMission.user_id == user_id, DailyMission.mission_date == today)
        .order_by(DailyMission.estimated_minutes.asc())
    ).all()

    if not existing:
        used_minutes = 0
        # 1. Due revisions
        now = datetime.now(UTC)
        due_reviews = db.scalars(
            select(StudentDsaReview)
            .where(StudentDsaReview.user_id == user_id, StudentDsaReview.due_at <= now)
            .order_by(StudentDsaReview.due_at.asc())
            .limit(2)
        ).all()
        topics = {t.id: t for t in db.scalars(select(DsaTopic)).all()}

        for rev in due_reviews:
            if used_minutes + 20 > budget:
                break
            topic = topics.get(rev.topic_id)
            if topic:
                db.add(
                    DailyMission(
                        user_id=user_id,
                        mission_date=today,
                        mission_type="REVISION",
                        target_id=topic.id,
                        title=f"Revise: {topic.title}",
                        estimated_minutes=20,
                    )
                )
                used_minutes += 20

        # 2. Next unlocked roadmap lesson + practice problem
        roadmap = get_my_roadmap(db, user_id)
        if roadmap.recommended_next and used_minutes + 25 <= budget:
            nxt = roadmap.recommended_next
            db.add(
                DailyMission(
                    user_id=user_id,
                    mission_date=today,
                    mission_type="LESSON",
                    target_id=nxt.dsa_topic_id,
                    title=f"Lesson: {nxt.topic_title}",
                    estimated_minutes=25,
                )
            )
            used_minutes += 25

            prob = db.scalar(
                select(DsaProblem).where(DsaProblem.topic_id == nxt.dsa_topic_id).limit(1)
            )
            if prob and used_minutes + 30 <= budget:
                db.add(
                    DailyMission(
                        user_id=user_id,
                        mission_date=today,
                        mission_type="PRACTICE",
                        target_id=prob.id,
                        title=f"Solve ({prob.difficulty}): {prob.title}",
                        estimated_minutes=30,
                    )
                )
                used_minutes += 30

        # 3. Diagnostic quiz if never assessed
        has_skills = db.scalar(
            select(StudentSkillMastery).where(StudentSkillMastery.user_id == user_id).limit(1)
        )
        diag = db.scalar(select(Assessment).where(Assessment.slug == "skill-dna-diagnostic-v1"))
        if has_skills is None and diag is not None and used_minutes + 20 <= budget:
            db.add(
                DailyMission(
                    user_id=user_id,
                    mission_date=today,
                    mission_type="QUIZ",
                    target_id=diag.id,
                    title="Complete Skill DNA Baseline Diagnostic",
                    estimated_minutes=20,
                )
            )
            used_minutes += 20

        db.commit()
        existing = db.scalars(
            select(DailyMission).where(
                DailyMission.user_id == user_id, DailyMission.mission_date == today
            )
        ).all()

    planned = sum(m.estimated_minutes for m in existing)
    return DailyMissionsTodayOut(
        mission_date=today,
        daily_budget_minutes=budget,
        planned_minutes=planned,
        missions=[
            DailyMissionOut(
                id=m.id,
                mission_date=m.mission_date,
                mission_type=m.mission_type,
                target_id=m.target_id,
                title=m.title,
                estimated_minutes=m.estimated_minutes,
                status=m.status,
            )
            for m in existing
        ],
    )


def complete_daily_mission(
    db: Session,
    user_id: uuid.UUID,
    mission_id: uuid.UUID,
    payload: MissionCompleteIn,
) -> DailyMissionOut:
    mission = db.scalar(select(DailyMission).where(DailyMission.id == mission_id))
    if mission is None or mission.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mission not found.")

    if mission.status != "COMPLETED":
        mission.status = "COMPLETED"
        db.add(
            MissionCompletion(
                mission_id=mission.id,
                user_id=user_id,
                actual_minutes=payload.actual_minutes,
            )
        )
        db.commit()
        db.refresh(mission)

    return DailyMissionOut(
        id=mission.id,
        mission_date=mission.mission_date,
        mission_type=mission.mission_type,
        target_id=mission.target_id,
        title=mission.title,
        estimated_minutes=mission.estimated_minutes,
        status=mission.status,
    )


def reschedule_daily_mission(
    db: Session,
    user_id: uuid.UUID,
    mission_id: uuid.UUID,
) -> DailyMissionOut:
    mission = db.scalar(select(DailyMission).where(DailyMission.id == mission_id))
    if mission is None or mission.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mission not found.")
    mission.mission_date = mission.mission_date + timedelta(days=1)
    mission.status = "RESCHEDULED"
    db.commit()
    db.refresh(mission)
    return DailyMissionOut(
        id=mission.id,
        mission_date=mission.mission_date,
        mission_type=mission.mission_type,
        target_id=mission.target_id,
        title=mission.title,
        estimated_minutes=mission.estimated_minutes,
        status=mission.status,
    )


def get_weekly_analytics(db: Session, user_id: uuid.UUID) -> WeeklyAnalyticsOut:
    now = datetime.now(UTC)
    week_ago = now.date() - timedelta(days=6)
    profile = db.scalar(select(StudentProfile).where(StudentProfile.user_id == user_id))
    target_minutes = (profile.weekly_study_hours if profile else 10) * 60

    missions = db.scalars(
        select(DailyMission).where(
            DailyMission.user_id == user_id,
            DailyMission.mission_date >= week_ago,
        )
    ).all()
    completions = db.scalars(
        select(MissionCompletion)
        .where(
            MissionCompletion.user_id == user_id,
            MissionCompletion.completed_at >= now - timedelta(days=7),
        )
        .order_by(MissionCompletion.completed_at.desc())
    ).all()

    completed_minutes = sum(c.actual_minutes for c in completions)
    completed_dates = {c.completed_at.date() for c in completions}
    streak = 0
    cursor = now.date()
    while cursor in completed_dates:
        streak += 1
        cursor -= timedelta(days=1)

    total = len(missions)
    done_count = sum(1 for m in missions if m.status == "COMPLETED")
    rate = round((done_count / total) * 100) if total else 0

    return WeeklyAnalyticsOut(
        weekly_target_minutes=target_minutes,
        completed_minutes=completed_minutes,
        missions_completed=done_count,
        missions_total=total,
        streak_days=streak,
        completion_rate_percent=rate,
        last_completed_at=completions[0].completed_at if completions else None,
    )
