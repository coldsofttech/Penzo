"""Identifiers for matching statements to accounts, and two account types renamed.

``card`` becomes ``credit``, and ``paypal`` becomes ``wallet`` with PayPal as its institution.

Revision ID: 0004
Revises: 0003
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None

_COLUMNS = {
    "account_number": 34,
    "sort_code": 6,
    "ifsc": 11,
    "routing_number": 9,
    "card_ending": 5,
    "email": 254,
}


def upgrade() -> None:
    for name, length in _COLUMNS.items():
        op.add_column("account", sa.Column(name, sa.String(length), nullable=True))
    op.execute("UPDATE account SET type = 'credit' WHERE type = 'card'")
    op.execute("UPDATE account SET bank = 'PayPal' WHERE type = 'paypal' AND bank IS NULL")
    op.execute("UPDATE account SET type = 'wallet' WHERE type = 'paypal'")


def downgrade() -> None:
    op.execute("UPDATE account SET type = 'paypal' WHERE type = 'wallet'")
    op.execute("UPDATE account SET type = 'card' WHERE type = 'credit'")
    for name in reversed(_COLUMNS):
        op.drop_column("account", name)
