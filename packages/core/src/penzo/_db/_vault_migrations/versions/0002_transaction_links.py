"""Add the tables for refund links, confirmed transfer pairs and dismissed suggestions.

Revision ID: 0002
Revises: 0001
"""

from __future__ import annotations

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None

_TABLES = ("txn_refund", "transfer_paired", "transfer_dismissed")


def upgrade() -> None:
    """Create the link tables."""
    from alembic import op

    from penzo._db._base import _VaultBase
    from penzo._db._vault_migrations._tables import _link_tables  # noqa: F401 - registers them

    for name in _TABLES:
        _VaultBase.metadata.tables[name].create(op.get_bind())


def downgrade() -> None:
    """Drop the link tables."""
    from alembic import op

    for name in _TABLES:
        op.drop_table(name)
