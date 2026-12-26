"""Names typed on accounts that the admin dismissed.

Revision ID: 0008
Revises: 0007
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0008"
down_revision = "0007"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "dismissed_institution",
        sa.Column("name_key", sa.String(240), primary_key=True),
    )


def downgrade() -> None:
    op.drop_table("dismissed_institution")
