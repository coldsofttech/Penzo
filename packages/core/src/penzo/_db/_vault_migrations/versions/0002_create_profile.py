"""Create the profile table.

Revision ID: 0002
Revises: 0001
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

from penzo._db._types import _UtcDateTime

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create the profile table and its index."""
    op.create_table(
        "profile",
        sa.Column("id", sa.String(36), nullable=False),
        sa.Column("name", sa.String(60), nullable=False),
        sa.Column("name_key", sa.String(240), nullable=False),
        sa.Column("type", sa.String(6), nullable=False),
        sa.Column("avatar", sa.String(20), nullable=False),
        sa.Column("tax_region", sa.String(2), nullable=False),
        sa.Column("date_of_birth", sa.Date(), nullable=True),
        sa.Column("created_at", _UtcDateTime(), nullable=False),
        sa.Column("type_since", _UtcDateTime(), nullable=False),
        sa.Column("archived_at", _UtcDateTime(), nullable=True),
        sa.Column("deleted_at", _UtcDateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id", name="pk_profile"),
    )
    op.create_index(
        "profile_name_key_active",
        "profile",
        ["name_key"],
        unique=True,
        sqlite_where=sa.text("deleted_at IS NULL"),
    )


def downgrade() -> None:
    """Drop the profile table and its index."""
    op.drop_index("profile_name_key_active", table_name="profile")
    op.drop_table("profile")
