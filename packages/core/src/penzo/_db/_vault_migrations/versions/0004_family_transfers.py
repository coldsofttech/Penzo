"""Transfers between the accounts of different profiles.

Revision ID: 0004
Revises: 0003
"""

from __future__ import annotations

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Mark the receiving side of a family transfer, and add its category."""
    import sqlalchemy as sa
    from alembic import op

    from penzo.categories._seed import _add_shipped

    column: sa.Column[bool] = sa.Column(
        "transfer_received", sa.Boolean(), nullable=False, server_default="0"
    )
    op.add_column("txn", column)
    _add_shipped(op.get_bind(), "transfers.between_family_accounts")


def downgrade() -> None:
    """Forget which side received. The category stays, as transactions may use it."""
    from alembic import op

    op.drop_column("txn", "transfer_received")
