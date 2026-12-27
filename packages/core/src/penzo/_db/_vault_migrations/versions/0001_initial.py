"""Create the family database's tables.

Revision ID: 0001
Revises:
"""

from __future__ import annotations

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create every table, its indexes and the imported-values lock."""
    from penzo._db._vault_migrations._tables import _family, _ledger, _profile

    _profile._create()
    _ledger._create()
    _family._create()


def downgrade() -> None:
    """Drop every table, in the reverse order of creation."""
    from penzo._db._vault_migrations._tables import _family, _ledger, _profile

    _family._drop()
    _ledger._drop()
    _profile._drop()
