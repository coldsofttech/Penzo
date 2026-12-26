"""An account's bank is now its institution, as not every one is a bank.

The type updates repeat 0004 for databases that ran it before it renamed both types.

Revision ID: 0005
Revises: 0004
"""

from __future__ import annotations

from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("UPDATE account SET bank = 'PayPal' WHERE type = 'paypal' AND bank IS NULL")
    op.execute("UPDATE account SET type = 'wallet' WHERE type = 'paypal'")
    op.execute("UPDATE account SET type = 'credit' WHERE type = 'card'")
    op.alter_column("account", "bank", new_column_name="institution")


def downgrade() -> None:
    op.alter_column("account", "institution", new_column_name="bank")
