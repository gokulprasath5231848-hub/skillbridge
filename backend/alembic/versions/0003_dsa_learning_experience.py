"""Create DSA lessons, problems, attempts, and spaced review tables.

Revision ID: 0003_dsa_learning_experience
Revises: 0002_dsa_curriculum_foundation
Create Date: 2026-12-15
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0003_dsa_learning_experience"
down_revision: str | Sequence[str] | None = "0002_dsa_curriculum_foundation"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "dsa_lessons",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "topic_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("dsa_topics.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("title", sa.String(length=160), nullable=False),
        sa.Column("learning_objectives", postgresql.JSONB(), nullable=False),
        sa.Column("analogy_md", sa.Text(), nullable=False),
        sa.Column("explanation_md", sa.Text(), nullable=False),
        sa.Column("visual_config", postgresql.JSONB(), nullable=False),
        sa.Column("walkthrough_md", sa.Text(), nullable=False),
        sa.Column("pseudocode", sa.Text(), nullable=False),
        sa.Column("cpp_code", sa.Text(), nullable=False),
        sa.Column("time_complexity", sa.String(length=64), nullable=False),
        sa.Column("space_complexity", sa.String(length=64), nullable=False),
        sa.Column("edge_cases", postgresql.JSONB(), nullable=False),
        sa.Column("common_mistakes", postgresql.JSONB(), nullable=False),
        sa.Column("checkpoint_questions", postgresql.JSONB(), nullable=False),
        sa.Column(
            "availability_status", sa.String(length=16), nullable=False, server_default="AVAILABLE"
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_dsa_lessons_topic_id", "dsa_lessons", ["topic_id"], unique=True)

    op.create_table(
        "dsa_problems",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "topic_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("dsa_topics.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("slug", sa.String(length=120), nullable=False),
        sa.Column("title", sa.String(length=160), nullable=False),
        sa.Column("difficulty", sa.String(length=16), nullable=False),
        sa.Column("pattern", sa.String(length=80), nullable=False),
        sa.Column("learning_objective", sa.Text(), nullable=False),
        sa.Column("source_platform", sa.String(length=64), nullable=False),
        sa.Column("external_url", sa.String(length=512), nullable=True),
        sa.Column("explanation_ref", sa.Text(), nullable=False, server_default=""),
        sa.Column("verification_status", sa.String(length=24), nullable=False),
    )
    op.create_index("ix_dsa_problems_topic_id", "dsa_problems", ["topic_id"])
    op.create_index("ix_dsa_problems_slug", "dsa_problems", ["slug"], unique=True)

    op.create_table(
        "dsa_problem_attempts",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "problem_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("dsa_problems.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("status", sa.String(length=24), nullable=False, server_default="ATTEMPTED"),
        sa.Column("notes", sa.Text(), nullable=False, server_default=""),
        sa.Column("attempted_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("user_id", "problem_id", name="uq_dsa_problem_attempt"),
    )
    op.create_index("ix_dsa_problem_attempts_user_id", "dsa_problem_attempts", ["user_id"])
    op.create_index("ix_dsa_problem_attempts_problem_id", "dsa_problem_attempts", ["problem_id"])

    op.create_table(
        "student_dsa_reviews",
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
        sa.Column("due_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("interval_days", sa.Integer(), nullable=False, server_default="3"),
        sa.Column("last_reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("review_outcome", sa.String(length=32), nullable=True),
        sa.UniqueConstraint("user_id", "topic_id", name="uq_student_dsa_review"),
    )
    op.create_index("ix_student_dsa_reviews_user_id", "student_dsa_reviews", ["user_id"])
    op.create_index("ix_student_dsa_reviews_topic_id", "student_dsa_reviews", ["topic_id"])
    op.create_index("ix_student_dsa_reviews_due_at", "student_dsa_reviews", ["due_at"])


def downgrade() -> None:
    op.drop_table("student_dsa_reviews")
    op.drop_table("dsa_problem_attempts")
    op.drop_table("dsa_problems")
    op.drop_table("dsa_lessons")
