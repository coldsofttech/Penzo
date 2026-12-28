"""Link the two sides of a transfer between accounts.

Revision ID: 0003
Revises: 0002
"""

from __future__ import annotations

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Add the id the two sides of a transfer share."""
    import sqlalchemy as sa
    from alembic import op

    op.add_column("txn", sa.Column("transfer_id", sa.String(36), nullable=True))
    op.create_index("ix_txn_transfer_id", "txn", ["transfer_id"])


def downgrade() -> None:
    """Forget which transactions are linked."""
    from alembic import op

    op.drop_index("ix_txn_transfer_id", "txn")
    op.drop_column("txn", "transfer_id")
