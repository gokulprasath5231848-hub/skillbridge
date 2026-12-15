"""Create career track, roadmap, and daily mission tables.

Revision ID: 0005_roadmaps_and_missions
Revises: 0004_skill_dna_and_assessments
Create Date: 2026-12-15
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0005_roadmaps_and_missions"
down_revision: str | Sequence[str] | None = "0004_skill_dna_and_assessments"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "career_tracks",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("slug", sa.String(length=80), nullable=False),
        sa.Column("title", sa.String(length=120), nullable=False),
        sa.Column("description", sa.Text(), nullable=False, server_default=""),
        sa.Column("suggested_hours_per_week", sa.Integer(), nullable=False, server_default="10"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
    )
    op.create_index("ix_career_tracks_slug", "career_tracks", ["slug"], unique=True)

    op.create_table(
        "career_track_skills",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "track_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("career_tracks.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "dsa_topic_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("dsa_topics.id", ondelete="CASCADE"),
            nullable=True,
        ),
        sa.Column("priority_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("is_required", sa.Boolean(), nullable=False, server_default=sa.true()),
    )
    op.create_index("ix_career_track_skills_track_id", "career_track_skills", ["track_id"])

    op.create_table(
        "roadmap_enrollments",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "track_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("career_tracks.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("status", sa.String(length=24), nullable=False, server_default="ACTIVE"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_roadmap_enrollments_user_id", "roadmap_enrollments", ["user_id"])
    op.create_index("ix_roadmap_enrollments_track_id", "roadmap_enrollments", ["track_id"])

    op.create_table(
        "roadmap_items",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "enrollment_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("roadmap_enrollments.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "dsa_topic_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("dsa_topics.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("sequence_order", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=24), nullable=False, server_default="LOCKED"),
        sa.Column("unlocked_at", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("enrollment_id", "dsa_topic_id", name="uq_roadmap_item_topic"),
    )
    op.create_index("ix_roadmap_items_enrollment_id", "roadmap_items", ["enrollment_id"])
    op.create_index("ix_roadmap_items_dsa_topic_id", "roadmap_items", ["dsa_topic_id"])

    op.create_table(
        "daily_missions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("mission_date", sa.Date(), nullable=False),
        sa.Column("mission_type", sa.String(length=24), nullable=False),
        sa.Column("target_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("estimated_minutes", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=24), nullable=False, server_default="PENDING"),
        sa.UniqueConstraint(
            "user_id",
            "mission_date",
            "mission_type",
            "target_id",
            name="uq_daily_mission_target",
        ),
    )
    op.create_index("ix_daily_missions_user_id", "daily_missions", ["user_id"])
    op.create_index("ix_daily_missions_mission_date", "daily_missions", ["mission_date"])

    op.create_table(
        "mission_completions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "mission_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("daily_missions.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("actual_minutes", sa.Integer(), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("mission_id", name="uq_mission_completion_mission"),
    )
    op.create_index("ix_mission_completions_mission_id", "mission_completions", ["mission_id"])
    op.create_index("ix_mission_completions_user_id", "mission_completions", ["user_id"])


def downgrade() -> None:
    op.drop_table("mission_completions")
    op.drop_table("daily_missions")
    op.drop_table("roadmap_items")
    op.drop_table("roadmap_enrollments")
    op.drop_table("career_track_skills")
    op.drop_table("career_tracks")
