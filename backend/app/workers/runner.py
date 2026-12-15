import logging
import time
from datetime import UTC, datetime, timedelta

from sqlalchemy import select

from app.core.database import SessionLocal
from app.modules.competitive.connectors.codeforces import CodeforcesConnector
from app.modules.competitive.models import PlatformAccount, SyncJob, SyncLog
from app.modules.competitive.normalizer import persist_sync_bundle

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("cit_skillbridge.worker")

MAX_SYNC_ATTEMPTS = 3


def process_next_sync_job() -> bool:
    """Claim and execute one queued sync job using FOR UPDATE SKIP LOCKED."""
    now = datetime.now(UTC)
    started = time.monotonic()
    with SessionLocal() as db:
        job = db.scalar(
            select(SyncJob)
            .where(SyncJob.status == "QUEUED", SyncJob.next_run_at <= now)
            .order_by(SyncJob.next_run_at.asc())
            .with_for_update(skip_locked=True)
            .limit(1)
        )
        if job is None:
            return False

        job.status = "RUNNING"
        job.locked_at = now
        job.attempts += 1
        db.commit()

        account = db.scalar(
            select(PlatformAccount).where(PlatformAccount.id == job.platform_account_id)
        )
        if account is None:
            job.status = "FAILED"
            job.error_message = "Platform account no longer exists."
            db.commit()
            return True

        try:
            if account.platform != "CODEFORCES":
                raise ValueError(f"Auto-sync is not enabled for {account.platform}.")
            connector = CodeforcesConnector()
            bundle = connector.fetch_sync_bundle(account.handle)
            count = persist_sync_bundle(db, account, bundle)
            job.status = "SUCCEEDED"
            job.error_message = None
            duration_ms = int((time.monotonic() - started) * 1000)
            db.add(
                SyncLog(
                    sync_job_id=job.id,
                    status="SUCCEEDED",
                    items_processed=count,
                    duration_ms=duration_ms,
                    message=f"Synced Codeforces handle {account.handle}",
                )
            )
            db.commit()
        except Exception as exc:
            duration_ms = int((time.monotonic() - started) * 1000)
            account.sync_status = "ERROR"
            if job.attempts < MAX_SYNC_ATTEMPTS:
                job.status = "QUEUED"
                job.next_run_at = datetime.now(UTC) + timedelta(minutes=2**job.attempts)
            else:
                job.status = "FAILED"
            job.error_message = str(exc)[:500]
            db.add(
                SyncLog(
                    sync_job_id=job.id,
                    status="FAILED",
                    items_processed=0,
                    duration_ms=duration_ms,
                    message=str(exc)[:500],
                )
            )
            db.commit()
        return True


def main() -> None:
    logger.info("Starting CIT SkillBridge background worker...")
    while True:
        try:
            processed = process_next_sync_job()
            if not processed:
                time.sleep(5)
        except Exception:
            logger.exception("Worker loop error; retrying in 10s.")
            time.sleep(10)


if __name__ == "__main__":
    main()
