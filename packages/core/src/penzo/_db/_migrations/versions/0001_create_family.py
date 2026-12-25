"""Create the family table.

Revision ID: 0001
Revises:
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

from penzo._db._types import _UtcDateTime

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create the family table and its index."""
    op.create_table(
        "family",
        sa.Column("id", sa.String(36), nullable=False),
        sa.Column("name", sa.String(60), nullable=False),
        sa.Column("name_key", sa.String(240), nullable=False),
        sa.Column("password_hash", sa.String(256), nullable=False),
        sa.Column("created_at", _UtcDateTime(), nullable=False),
        sa.Column("deleted_at", _UtcDateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id", name="pk_family"),
    )
    op.create_index(
        "family_name_key_active",
        "family",
        ["name_key"],
        unique=True,
        sqlite_where=sa.text("deleted_at IS NULL"),
    )


def downgrade() -> None:
    """Drop the family table and its index."""
    op.drop_index("family_name_key_active", table_name="family")
    op.drop_table("family")
