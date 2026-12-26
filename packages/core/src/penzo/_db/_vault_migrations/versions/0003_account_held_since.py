"""When an account was transferred to its owner, so it queues behind their own accounts.

Revision ID: 0003
Revises: 0002
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

from penzo._db._types import _UtcDateTime

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("account", sa.Column("held_since", _UtcDateTime(), nullable=True))


def downgrade() -> None:
    op.drop_column("account", "held_since")
