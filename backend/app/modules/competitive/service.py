import uuid
from collections import defaultdict
from datetime import UTC, datetime, timedelta

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.auth.service import record_audit_event
from app.modules.competitive.connectors.base import PlatformConnector, validate_platform_handle
from app.modules.competitive.connectors.codechef import CodeChefConnector
from app.modules.competitive.connectors.codeforces import CodeforcesConnector
from app.modules.competitive.connectors.hackerrank import HackerRankConnector
from app.modules.competitive.models import (
    Achievement,
    CodingGoal,
    CodingSubmission,
    ContestHistory,
    PlatformAccount,
    PlatformSnapshot,
    SyncJob,
)
from app.modules.competitive.schemas import (
    AchievementOut,
    CodingGoalIn,
    CodingGoalOut,
    CodingIntelligenceOut,
    CompetitiveHistoryOut,
    CompetitiveSummaryOut,
    ContestHistoryOut,
    ManualEvidenceIn,
    PlatformAccountOut,
    PlatformCardOut,
    PlatformConnectIn,
    RatingPointOut,
    SupportedPlatformOut,
    TopicSignalOut,
)

CONNECTORS: dict[str, PlatformConnector] = {
    "CODEFORCES": CodeforcesConnector(),
    "HACKERRANK": HackerRankConnector(),
    "CODECHEF": CodeChefConnector(),
}


def list_supported_platforms() -> list[SupportedPlatformOut]:
    return [
        SupportedPlatformOut(
            platform="CODEFORCES",
            display_name="Codeforces",
            supports_auto_sync=True,
            verification_method="API_VERIFIED",
            notes="Official Codeforces public API sync (rating, contests, submissions).",
        ),
        SupportedPlatformOut(
            platform="HACKERRANK",
            display_name="HackerRank",
            supports_auto_sync=False,
            verification_method="MANUAL_EVIDENCE",
            notes="Authorized profile URL linking and evidence-based badges/certifications.",
        ),
        SupportedPlatformOut(
            platform="CODECHEF",
            display_name="CodeChef",
            supports_auto_sync=False,
            verification_method="MANUAL_EVIDENCE",
            notes="Authorized profile URL linking and evidence-based contest/star records.",
        ),
    ]


def connect_platform_account(
    db: Session,
    user_id: uuid.UUID,
    payload: PlatformConnectIn,
    ip_address: str | None,
) -> PlatformAccountOut:
    try:
        safe_handle = validate_platform_handle(payload.handle)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    connector = CONNECTORS[payload.platform]
    profile_url = connector.build_profile_url(safe_handle)

    account = db.scalar(
        select(PlatformAccount).where(
            PlatformAccount.user_id == user_id,
            PlatformAccount.platform == payload.platform,
        )
    )
    if account is None:
        account = PlatformAccount(
            user_id=user_id,
            platform=payload.platform,
            handle=safe_handle,
            profile_url=profile_url,
            verification_method="PENDING_SYNC"
            if connector.supports_auto_sync
            else "LINKED_PROFILE",
            sync_status="QUEUED" if connector.supports_auto_sync else "MANUAL_ONLY",
        )
        db.add(account)
        db.flush()
    else:
        account.handle = safe_handle
        account.profile_url = profile_url

    if connector.supports_auto_sync:
        db.add(SyncJob(platform_account_id=account.id, job_type="CODEFORCES_SYNC", status="QUEUED"))

    record_audit_event(
        db,
        event_type="competitive.account_connected",
        actor_user_id=user_id,
        target_type="platform_account",
        target_id=str(account.id),
        ip_address=ip_address,
        details={"platform": payload.platform},
    )
    db.commit()
    db.refresh(account)

    return PlatformAccountOut(
        id=account.id,
        platform=account.platform,
        handle=account.handle,
        profile_url=account.profile_url,
        verification_method=account.verification_method,
        sync_status=account.sync_status,
        last_synced_at=account.last_synced_at,
    )


def delete_platform_account(db: Session, user_id: uuid.UUID, account_id: uuid.UUID) -> None:
    account = db.scalar(select(PlatformAccount).where(PlatformAccount.id == account_id))
    if account is None or account.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found.")
    db.delete(account)
    db.commit()


def enqueue_platform_sync(
    db: Session,
    user_id: uuid.UUID,
    account_id: uuid.UUID,
) -> dict[str, str]:
    account = db.scalar(select(PlatformAccount).where(PlatformAccount.id == account_id))
    if account is None or account.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found.")

    if not CONNECTORS[account.platform].supports_auto_sync:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{account.platform} uses evidence-based manual tracking rather than auto-sync.",
        )

    now = datetime.now(UTC)
    if account.last_synced_at and (now - account.last_synced_at) < timedelta(minutes=2):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Sync cooldown active. Please wait 2 minutes between manual syncs.",
        )

    account.sync_status = "QUEUED"
    db.add(SyncJob(platform_account_id=account.id, job_type="CODEFORCES_SYNC", status="QUEUED"))
    db.commit()
    return {"status": "queued", "platform": account.platform}


def submit_manual_evidence(
    db: Session,
    user_id: uuid.UUID,
    payload: ManualEvidenceIn,
) -> AchievementOut:
    account = db.scalar(
        select(PlatformAccount).where(
            PlatformAccount.user_id == user_id,
            PlatformAccount.platform == payload.platform,
        )
    )
    now = datetime.now(UTC)
    ach = Achievement(
        user_id=user_id,
        platform_account_id=account.id if account else None,
        platform=payload.platform,
        title=payload.title.strip(),
        category=payload.category,
        evidence_url=str(payload.evidence_url) if payload.evidence_url else None,
        verification_status="PENDING_VERIFICATION",
        issued_at=now,
    )
    db.add(ach)

    if account and (payload.reported_rating is not None or payload.problems_solved is not None):
        db.add(
            PlatformSnapshot(
                platform_account_id=account.id,
                current_rating=payload.reported_rating,
                max_rating=payload.reported_rating,
                rank_label="Manual Evidence",
                problems_solved_count=payload.problems_solved or 0,
                source_type="MANUAL",
                retrieved_at=now,
            )
        )

    db.commit()
    db.refresh(ach)
    return AchievementOut(
        id=ach.id,
        platform=ach.platform,
        title=ach.title,
        category=ach.category,
        evidence_url=ach.evidence_url,
        verification_status=ach.verification_status,
        issued_at=ach.issued_at,
    )


def get_competitive_summary(db: Session, user_id: uuid.UUID) -> CompetitiveSummaryOut:
    accounts = {
        a.platform: a
        for a in db.scalars(select(PlatformAccount).where(PlatformAccount.user_id == user_id)).all()
    }

    cards: list[PlatformCardOut] = []
    for plat in ("CODEFORCES", "HACKERRANK", "CODECHEF"):
        acc = accounts.get(plat)
        if acc is None:
            cards.append(
                PlatformCardOut(
                    platform=plat,
                    connected=False,
                    account_id=None,
                    handle=None,
                    profile_url=None,
                    verification_method=None,
                    sync_status=None,
                    last_synced_at=None,
                    current_rating=None,
                    max_rating=None,
                    rank_label=None,
                    problems_solved_count=0,
                    source_type=None,
                )
            )
            continue

        latest_snap = db.scalar(
            select(PlatformSnapshot)
            .where(PlatformSnapshot.platform_account_id == acc.id)
            .order_by(PlatformSnapshot.retrieved_at.desc())
            .limit(1)
        )
        cards.append(
            PlatformCardOut(
                platform=plat,
                connected=True,
                account_id=acc.id,
                handle=acc.handle,
                profile_url=acc.profile_url,
                verification_method=acc.verification_method,
                sync_status=acc.sync_status,
                last_synced_at=acc.last_synced_at,
                current_rating=latest_snap.current_rating if latest_snap else None,
                max_rating=latest_snap.max_rating if latest_snap else None,
                rank_label=latest_snap.rank_label if latest_snap else None,
                problems_solved_count=latest_snap.problems_solved_count if latest_snap else 0,
                source_type=latest_snap.source_type if latest_snap else None,
            )
        )

    # Coding Intelligence across synced submissions (never claims mastery from tags alone)
    account_ids = [a.id for a in accounts.values()]
    submissions = (
        db.scalars(
            select(CodingSubmission).where(CodingSubmission.platform_account_id.in_(account_ids))
        ).all()
        if account_ids
        else []
    )
    tag_stats: dict[str, list[bool]] = defaultdict(list)
    for sub in submissions:
        is_ok = sub.verdict == "OK"
        for tag in sub.tags:
            tag_stats[tag].append(is_ok)

    signals = [
        TopicSignalOut(
            tag=tag,
            total_attempts=len(outcomes),
            accepted_count=sum(1 for ok in outcomes if ok),
            acceptance_rate_percent=round((sum(1 for ok in outcomes if ok) / len(outcomes)) * 100),
        )
        for tag, outcomes in tag_stats.items()
    ]
    frequent = sorted(signals, key=lambda s: s.total_attempts, reverse=True)[:5]
    weak = [
        s
        for s in sorted(signals, key=lambda s: s.acceptance_rate_percent)
        if s.acceptance_rate_percent < 60
    ][:5]

    intelligence = CodingIntelligenceOut(
        frequently_practiced=frequent,
        weak_topic_signals=weak,
        total_submissions_analyzed=len(submissions),
        disclaimer=(
            "Platform problem tags are practice signals only; verified mastery is tracked in "
            "Skill DNA and DSA Mastery checkpoints."
        ),
    )

    achievements = db.scalars(
        select(Achievement)
        .where(Achievement.user_id == user_id)
        .order_by(Achievement.issued_at.desc())
    ).all()
    goals = db.scalars(
        select(CodingGoal)
        .where(CodingGoal.user_id == user_id)
        .order_by(CodingGoal.created_at.desc())
    ).all()

    return CompetitiveSummaryOut(
        platform_cards=cards,
        intelligence=intelligence,
        achievements=[
            AchievementOut(
                id=a.id,
                platform=a.platform,
                title=a.title,
                category=a.category,
                evidence_url=a.evidence_url,
                verification_status=a.verification_status,
                issued_at=a.issued_at,
            )
            for a in achievements
        ],
        goals=[
            CodingGoalOut(
                id=g.id,
                platform=g.platform,
                title=g.title,
                target_value=g.target_value,
                current_value=g.current_value,
                status=g.status,
            )
            for g in goals
        ],
    )


def get_competitive_history(db: Session, user_id: uuid.UUID) -> CompetitiveHistoryOut:
    accounts = {
        a.id: a
        for a in db.scalars(select(PlatformAccount).where(PlatformAccount.user_id == user_id)).all()
    }
    if not accounts:
        return CompetitiveHistoryOut(rating_series=[], contests=[])

    account_ids = list(accounts.keys())
    snaps = db.scalars(
        select(PlatformSnapshot)
        .where(PlatformSnapshot.platform_account_id.in_(account_ids))
        .order_by(PlatformSnapshot.retrieved_at.asc())
    ).all()
    contests = db.scalars(
        select(ContestHistory)
        .where(ContestHistory.platform_account_id.in_(account_ids))
        .order_by(ContestHistory.contest_date.desc())
        .limit(50)
    ).all()

    return CompetitiveHistoryOut(
        rating_series=[
            RatingPointOut(
                platform=accounts[s.platform_account_id].platform,
                rating=s.current_rating,
                recorded_at=s.retrieved_at,
            )
            for s in snaps
            if s.current_rating is not None
        ],
        contests=[
            ContestHistoryOut(
                platform=accounts[c.platform_account_id].platform,
                contest_name=c.contest_name,
                rank=c.rank,
                old_rating=c.old_rating,
                new_rating=c.new_rating,
                contest_date=c.contest_date,
            )
            for c in contests
        ],
    )


def list_competitive_accounts(db: Session, user_id: uuid.UUID) -> list[PlatformAccountOut]:
    rows = db.scalars(select(PlatformAccount).where(PlatformAccount.user_id == user_id)).all()
    return [
        PlatformAccountOut(
            id=a.id,
            platform=a.platform,
            handle=a.handle,
            profile_url=a.profile_url,
            verification_method=a.verification_method,
            sync_status=a.sync_status,
            last_synced_at=a.last_synced_at,
        )
        for a in rows
    ]


def create_coding_goal(
    db: Session,
    user_id: uuid.UUID,
    payload: CodingGoalIn,
) -> CodingGoalOut:
    goal = CodingGoal(
        user_id=user_id,
        platform=payload.platform,
        title=payload.title.strip(),
        target_value=payload.target_value,
    )
    db.add(goal)
    db.commit()
    db.refresh(goal)
    return CodingGoalOut(
        id=goal.id,
        platform=goal.platform,
        title=goal.title,
        target_value=goal.target_value,
        current_value=goal.current_value,
        status=goal.status,
    )
