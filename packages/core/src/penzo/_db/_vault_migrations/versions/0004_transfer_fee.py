"""Keep the fee of a transfer between currencies on the side that sends.

Revision ID: 0004
Revises: 0003
"""

from __future__ import annotations

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Add the fee, in the sending account's minor units."""
    import sqlalchemy as sa
    from alembic import op

    op.add_column("txn", sa.Column("fee_minor", sa.BigInteger(), nullable=True))


def downgrade() -> None:
    """Drop the fee."""
    from alembic import op

    op.drop_column("txn", "fee_minor")
