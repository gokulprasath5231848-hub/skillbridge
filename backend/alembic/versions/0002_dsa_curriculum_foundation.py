"""Create DSA curriculum foundation tables.

Revision ID: 0002_dsa_curriculum_foundation
Revises: 0001_auth_and_student_profiles
Create Date: 2026-12-15
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0002_dsa_curriculum_foundation"
down_revision: str | Sequence[str] | None = "0001_auth_and_student_profiles"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "dsa_categories",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("stage_number", sa.Integer(), nullable=False),
        sa.Column("slug", sa.String(length=80), nullable=False),
        sa.Column("title", sa.String(length=160), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index(
        "ix_dsa_categories_stage_number", "dsa_categories", ["stage_number"], unique=True
    )
    op.create_index("ix_dsa_categories_slug", "dsa_categories", ["slug"], unique=True)

    op.create_table(
        "dsa_topics",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "category_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("dsa_categories.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "parent_topic_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("dsa_topics.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("slug", sa.String(length=100), nullable=False),
        sa.Column("title", sa.String(length=160), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False, server_default=""),
        sa.Column("difficulty", sa.String(length=16), nullable=False, server_default="FUNDAMENTAL"),
        sa.Column(
            "availability_status", sa.String(length=16), nullable=False, server_default="PLANNED"
        ),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("version", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_dsa_topics_category_id", "dsa_topics", ["category_id"])
    op.create_index("ix_dsa_topics_parent_topic_id", "dsa_topics", ["parent_topic_id"])
    op.create_index("ix_dsa_topics_slug", "dsa_topics", ["slug"], unique=True)
    op.create_index("ix_dsa_topics_availability_status", "dsa_topics", ["availability_status"])

    op.create_table(
        "dsa_topic_prerequisites",
        sa.Column(
            "topic_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("dsa_topics.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column(
            "prerequisite_topic_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("dsa_topics.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.CheckConstraint("topic_id <> prerequisite_topic_id", name="ck_dsa_prereq_no_self_loop"),
    )

    op.create_table(
        "dsa_curriculum_versions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "changed_by",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("change_summary", sa.String(length=255), nullable=False),
        sa.Column("snapshot", postgresql.JSONB(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index(
        "ix_dsa_curriculum_versions_created_at", "dsa_curriculum_versions", ["created_at"]
    )

    op.create_table(
        "student_dsa_progress",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "topic_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("dsa_topics.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "mastery_state", sa.String(length=24), nullable=False, server_default="NOT_STARTED"
        ),
        sa.Column("mastery_score", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("lesson_completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_practiced_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("user_id", "topic_id", name="uq_student_dsa_progress"),
    )
    op.create_index("ix_student_dsa_progress_user_id", "student_dsa_progress", ["user_id"])
    op.create_index("ix_student_dsa_progress_topic_id", "student_dsa_progress", ["topic_id"])


def downgrade() -> None:
    op.drop_table("student_dsa_progress")
    op.drop_table("dsa_curriculum_versions")
    op.drop_table("dsa_topic_prerequisites")
    op.drop_table("dsa_topics")
    op.drop_table("dsa_categories")
