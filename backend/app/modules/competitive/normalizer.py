from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.competitive.connectors.base import PlatformSyncBundle
from app.modules.competitive.models import (
    CodingSubmission,
    ContestHistory,
    PlatformAccount,
    PlatformSnapshot,
)


def persist_sync_bundle(
    db: Session,
    account: PlatformAccount,
    bundle: PlatformSyncBundle,
) -> int:
    """Persist normalized snapshot, deduplicated submissions, and contest history."""
    snap = bundle.snapshot
    db.add(
        PlatformSnapshot(
            platform_account_id=account.id,
            current_rating=snap.current_rating,
            max_rating=snap.max_rating,
            rank_label=snap.rank_label,
            problems_solved_count=snap.problems_solved_count,
            source_type=snap.source_type,
            retrieved_at=snap.retrieved_at,
        )
    )

    existing_sub_ids = {
        row
        for row in db.scalars(
            select(CodingSubmission.external_submission_id).where(
                CodingSubmission.platform_account_id == account.id
            )
        ).all()
    }
    inserted_items = 0
    for sub in bundle.submissions:
        if sub.external_submission_id and sub.external_submission_id not in existing_sub_ids:
            db.add(
                CodingSubmission(
                    platform_account_id=account.id,
                    external_submission_id=sub.external_submission_id,
                    problem_name=sub.problem_name,
                    problem_url=sub.problem_url,
                    tags=sub.tags,
                    verdict=sub.verdict,
                    language=sub.language,
                    source_type=sub.source_type,
                    submitted_at=sub.submitted_at,
                )
            )
            existing_sub_ids.add(sub.external_submission_id)
            inserted_items += 1

    existing_contest_ids = {
        row
        for row in db.scalars(
            select(ContestHistory.external_contest_id).where(
                ContestHistory.platform_account_id == account.id
            )
        ).all()
    }
    for c in bundle.contests:
        if c.external_contest_id and c.external_contest_id not in existing_contest_ids:
            db.add(
                ContestHistory(
                    platform_account_id=account.id,
                    external_contest_id=c.external_contest_id,
                    contest_name=c.contest_name,
                    rank=c.rank,
                    old_rating=c.old_rating,
                    new_rating=c.new_rating,
                    contest_date=c.contest_date,
                )
            )
            existing_contest_ids.add(c.external_contest_id)
            inserted_items += 1

    account.verification_method = bundle.verification_method
    account.sync_status = "SYNCED"
    account.last_synced_at = snap.retrieved_at
    db.flush()
    return inserted_items
