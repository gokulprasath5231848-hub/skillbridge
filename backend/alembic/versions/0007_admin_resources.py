"""Create DSA practice/learning resources table.

Revision ID: 0007_admin_resources
Revises: 0006_competitive_programming
Create Date: 2026-12-15
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0007_admin_resources"
down_revision: str | Sequence[str] | None = "0006_competitive_programming"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "dsa_resources",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "topic_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("dsa_topics.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("title", sa.String(length=160), nullable=False),
        sa.Column("resource_type", sa.String(length=32), nullable=False),
        sa.Column("url", sa.String(length=512), nullable=False),
        sa.Column("source_name", sa.String(length=80), nullable=False),
        sa.Column("verification_status", sa.String(length=24), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_dsa_resources_topic_id", "dsa_resources", ["topic_id"])


def downgrade() -> None:
    op.drop_table("dsa_resources")
