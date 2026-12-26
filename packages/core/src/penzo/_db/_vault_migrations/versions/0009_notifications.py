"""Notifications for each profile.

Revision ID: 0009
Revises: 0008
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

from penzo._db._types import _UtcDateTime

revision = "0009"
down_revision = "0008"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "notification",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("created_at", _UtcDateTime(), nullable=False),
        sa.Column("deleted_at", _UtcDateTime()),
        sa.Column("recipient_id", sa.String(36), sa.ForeignKey("profile.id"), nullable=False),
        sa.Column("kind", sa.String(30), nullable=False),
        sa.Column("subject_key", sa.String(240), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("text", sa.String(500), nullable=False),
        sa.Column("read_at", _UtcDateTime()),
        sa.Column("resolved_at", _UtcDateTime()),
        sa.Column("outcome", sa.String(200)),
    )
    op.create_index("ix_notification_recipient_id", "notification", ["recipient_id"])


def downgrade() -> None:
    op.drop_table("notification")
