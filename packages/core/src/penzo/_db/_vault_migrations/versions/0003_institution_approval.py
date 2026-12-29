"""Let an added bank or company wait for the admin's approval.

Those already added stay shared with the family.

Revision ID: 0003
Revises: 0002
"""

from __future__ import annotations

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Add who owns an institution, and whether approval was dismissed."""
    import sqlalchemy as sa
    from alembic import op

    op.add_column("institution", sa.Column("owner_id", sa.String(36), nullable=True))
    op.add_column(
        "institution",
        sa.Column("dismissed", sa.Boolean(), nullable=False, server_default=sa.false()),
    )
    op.create_index("ix_institution_owner_id", "institution", ["owner_id"])


def downgrade() -> None:
    """Drop the approval columns."""
    from alembic import op

    op.drop_index("ix_institution_owner_id", "institution")
    op.drop_column("institution", "dismissed")
    op.drop_column("institution", "owner_id")
