"""Create competitive programming tracker tables.

Revision ID: 0006_competitive_programming
Revises: 0005_roadmaps_and_missions
Create Date: 2026-12-15
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0006_competitive_programming"
down_revision: str | Sequence[str] | None = "0005_roadmaps_and_missions"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "platform_accounts",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("platform", sa.String(length=24), nullable=False),
        sa.Column("handle", sa.String(length=64), nullable=False),
        sa.Column("profile_url", sa.String(length=255), nullable=False),
        sa.Column("verification_method", sa.String(length=32), nullable=False),
        sa.Column("sync_status", sa.String(length=24), nullable=False, server_default="IDLE"),
        sa.Column("last_synced_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("user_id", "platform", name="uq_user_platform_account"),
    )
    op.create_index("ix_platform_accounts_user_id", "platform_accounts", ["user_id"])

    op.create_table(
        "platform_snapshots",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "platform_account_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("platform_accounts.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("current_rating", sa.Integer(), nullable=True),
        sa.Column("max_rating", sa.Integer(), nullable=True),
        sa.Column("rank_label", sa.String(length=64), nullable=True),
        sa.Column("problems_solved_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("source_type", sa.String(length=24), nullable=False),
        sa.Column("retrieved_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index(
        "ix_platform_snapshots_platform_account_id",
        "platform_snapshots",
        ["platform_account_id"],
    )
    op.create_index("ix_platform_snapshots_retrieved_at", "platform_snapshots", ["retrieved_at"])

    op.create_table(
        "coding_submissions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "platform_account_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("platform_accounts.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("external_submission_id", sa.String(length=64), nullable=False),
        sa.Column("problem_name", sa.String(length=200), nullable=False),
        sa.Column("problem_url", sa.String(length=512), nullable=True),
        sa.Column("tags", postgresql.JSONB(), nullable=False),
        sa.Column("verdict", sa.String(length=32), nullable=False),
        sa.Column("language", sa.String(length=64), nullable=False, server_default=""),
        sa.Column("source_type", sa.String(length=24), nullable=False),
        sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint(
            "platform_account_id", "external_submission_id", name="uq_cp_submission_dedup"
        ),
    )
    op.create_index(
        "ix_coding_submissions_platform_account_id", "coding_submissions", ["platform_account_id"]
    )
    op.create_index("ix_coding_submissions_submitted_at", "coding_submissions", ["submitted_at"])

    op.create_table(
        "contest_history",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "platform_account_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("platform_accounts.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("external_contest_id", sa.String(length=64), nullable=False),
        sa.Column("contest_name", sa.String(length=255), nullable=False),
        sa.Column("rank", sa.Integer(), nullable=True),
        sa.Column("old_rating", sa.Integer(), nullable=True),
        sa.Column("new_rating", sa.Integer(), nullable=True),
        sa.Column("contest_date", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint(
            "platform_account_id", "external_contest_id", name="uq_cp_contest_dedup"
        ),
    )
    op.create_index(
        "ix_contest_history_platform_account_id", "contest_history", ["platform_account_id"]
    )
    op.create_index("ix_contest_history_contest_date", "contest_history", ["contest_date"])

    op.create_table(
        "achievements",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "platform_account_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("platform_accounts.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("platform", sa.String(length=24), nullable=False),
        sa.Column("title", sa.String(length=160), nullable=False),
        sa.Column("category", sa.String(length=48), nullable=False),
        sa.Column("evidence_url", sa.String(length=512), nullable=True),
        sa.Column("verification_status", sa.String(length=24), nullable=False),
        sa.Column("issued_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_achievements_user_id", "achievements", ["user_id"])

    op.create_table(
        "sync_jobs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "platform_account_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("platform_accounts.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("job_type", sa.String(length=32), nullable=False),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("attempts", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("next_run_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("locked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_sync_jobs_platform_account_id", "sync_jobs", ["platform_account_id"])
    op.create_index("ix_sync_jobs_status", "sync_jobs", ["status"])
    op.create_index("ix_sync_jobs_next_run_at", "sync_jobs", ["next_run_at"])

    op.create_table(
        "sync_logs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "sync_job_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("sync_jobs.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("items_processed", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("duration_ms", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("message", sa.Text(), nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_sync_logs_sync_job_id", "sync_logs", ["sync_job_id"])

    op.create_table(
        "coding_goals",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("platform", sa.String(length=24), nullable=False),
        sa.Column("title", sa.String(length=160), nullable=False),
        sa.Column("target_value", sa.Integer(), nullable=False),
        sa.Column("current_value", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("status", sa.String(length=24), nullable=False, server_default="ACTIVE"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_coding_goals_user_id", "coding_goals", ["user_id"])


def downgrade() -> None:
    op.drop_table("coding_goals")
    op.drop_table("sync_logs")
    op.drop_table("sync_jobs")
    op.drop_table("achievements")
    op.drop_table("contest_history")
    op.drop_table("coding_submissions")
    op.drop_table("platform_snapshots")
    op.drop_table("platform_accounts")
