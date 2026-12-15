import uuid
from collections import defaultdict
from datetime import UTC, date, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.analytics.schemas import (
    ActivityHeatmapCellOut,
    DashboardAnalyticsOut,
    StageMasteryStatOut,
)
from app.modules.assessments.service import get_student_skill_dna
from app.modules.auth.models import StudentProfile
from app.modules.competitive.models import CodingSubmission, PlatformAccount
from app.modules.competitive.service import get_competitive_history, get_competitive_summary
from app.modules.dsa.models import DsaCategory, DsaTopic, StudentDsaProgress
from app.modules.roadmaps.models import MissionCompletion
from app.modules.roadmaps.service import (
    get_my_roadmap,
    get_or_generate_today_missions,
    get_weekly_analytics,
)


def get_unified_dashboard(db: Session, user_id: uuid.UUID) -> DashboardAnalyticsOut:
    """Aggregate persisted learning, Skill DNA, DSA, and CP metrics for the student dashboard."""
    now = datetime.now(UTC)
    profile = db.scalar(select(StudentProfile).where(StudentProfile.user_id == user_id))
    student_name = profile.full_name if profile else "Student"
    career_goal = (profile.career_interest if profile and profile.career_interest else None) or (
        "Software Engineer"
    )

    skill_dna = get_student_skill_dna(db, user_id)
    roadmap = get_my_roadmap(db, user_id)
    missions_today = get_or_generate_today_missions(db, user_id)
    weekly = get_weekly_analytics(db, user_id)
    cp_summary = get_competitive_summary(db, user_id)
    cp_history = get_competitive_history(db, user_id)

    # Stage mastery breakdown
    categories = db.scalars(select(DsaCategory).order_by(DsaCategory.stage_number.asc())).all()
    topics = db.scalars(select(DsaTopic)).all()
    progress_map = {
        p.topic_id: p.mastery_state
        for p in db.scalars(
            select(StudentDsaProgress).where(StudentDsaProgress.user_id == user_id)
        ).all()
    }

    topics_by_cat: dict[uuid.UUID, list[DsaTopic]] = defaultdict(list)
    for t in topics:
        topics_by_cat[t.category_id].append(t)

    stage_stats = []
    for cat in categories:
        cat_topics = topics_by_cat[cat.id]
        mastered = sum(1 for t in cat_topics if progress_map.get(t.id) == "MASTERED")
        active = sum(
            1
            for t in cat_topics
            if progress_map.get(t.id) in {"LEARNING", "PRACTICING", "NEEDS_REVISION"}
        )
        stage_stats.append(
            StageMasteryStatOut(
                stage_number=cat.stage_number,
                title=cat.title,
                total_topics=len(cat_topics),
                mastered_topics=mastered,
                learning_or_practicing=active,
            )
        )

    # 90-day coding + mission activity heatmap from persisted timestamps
    start_date = now.date() - timedelta(days=89)
    counts_by_day: dict[date, int] = defaultdict(int)

    completions = db.scalars(
        select(MissionCompletion).where(
            MissionCompletion.user_id == user_id,
            MissionCompletion.completed_at >= now - timedelta(days=90),
        )
    ).all()
    for c in completions:
        counts_by_day[c.completed_at.date()] += 1

    account_ids = [
        a.id
        for a in db.scalars(select(PlatformAccount).where(PlatformAccount.user_id == user_id)).all()
    ]
    if account_ids:
        subs = db.scalars(
            select(CodingSubmission).where(
                CodingSubmission.platform_account_id.in_(account_ids),
                CodingSubmission.submitted_at >= now - timedelta(days=90),
            )
        ).all()
        for s in subs:
            counts_by_day[s.submitted_at.date()] += 1

    heatmap = [
        ActivityHeatmapCellOut(
            activity_date=start_date + timedelta(days=offset),
            count=counts_by_day[start_date + timedelta(days=offset)],
        )
        for offset in range(90)
    ]

    recs = list(skill_dna.recommended_prerequisites)
    for sig in cp_summary.intelligence.weak_topic_signals[:3]:
        recs.append(f"Practice CP tag: {sig.tag} ({sig.acceptance_rate_percent}% AC)")

    return DashboardAnalyticsOut(
        student_name=student_name,
        career_goal=career_goal,
        overall_skill_dna_score=skill_dna.overall_score,
        recommended_next_topic_id=(
            str(roadmap.recommended_next.dsa_topic_id) if roadmap.recommended_next else None
        ),
        recommended_next_topic_title=(
            roadmap.recommended_next.topic_title if roadmap.recommended_next else None
        ),
        weekly_progress=weekly,
        today_missions=missions_today.missions,
        stage_mastery=stage_stats,
        platform_cards=cp_summary.platform_cards,
        rating_series=cp_history.rating_series,
        activity_heatmap=heatmap,
        coding_goals=cp_summary.goals,
        skill_gap_recommendations=recs,
        data_sources_note=(
            "All metrics are computed strictly from persisted SkillBridge assessments, "
            "DSA checkpoints, and verified/linked external platform records. "
            "Codeforces, HackerRank, and CodeChef ratings are never combined."
        ),
        generated_at=now,
    )
