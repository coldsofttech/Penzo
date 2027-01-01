"""Institutions the family's admin manages, and each profile's notifications."""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

from penzo._db._types import _UtcDateTime


def _create() -> None:
    op.create_table(
        "institution",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("created_at", _UtcDateTime(), nullable=False),
        sa.Column("deleted_at", _UtcDateTime(), nullable=True),
        sa.Column("name", sa.String(60), nullable=False),
        sa.Column("kind", sa.String(20), nullable=False),
        sa.Column("country", sa.String(2), nullable=True),
        # Who added it, while it waits for the admin's approval.
        sa.Column("owner_id", sa.String(36), nullable=True),
        sa.Column("dismissed", sa.Boolean(), nullable=False, server_default=sa.false()),
    )
    op.create_index("ix_institution_owner_id", "institution", ["owner_id"])
    # Names typed on accounts that the admin dismissed.
    op.create_table(
        "dismissed_institution",
        sa.Column("name_key", sa.String(240), primary_key=True),
    )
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


def _drop() -> None:
    for table in ("notification", "dismissed_institution", "institution"):
        op.drop_table(table)
