"""Create the family database's tables, with the default categories.

Revision ID: 0001
Revises:
"""

from __future__ import annotations

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


# Tables declared as models, in the order they are created.
_TABLES = (
    "category",
    "merchant",
    "category_rule",
    "category_learned",
    "txn_refund",
    "transfer_paired",
    "transfer_dismissed",
    "account_currency",
    "addon_data",
)


def upgrade() -> None:
    """Create every table, its indexes, the imported-values lock and the default categories."""
    from alembic import op

    from penzo._db._base import _VaultBase
    from penzo._db._vault_migrations._tables import (
        _category_tables,  # noqa: F401 - registers them
        _currency_tables,  # noqa: F401 - registers them
        _family,
        _formats,
        _ledger,
        _link_tables,  # noqa: F401 - registers them
        _passwords,
        _profile,
    )
    from penzo.categories._rows._seed import _default_rows

    _profile._create()
    _ledger._create()
    _family._create()
    _formats._create()
    _passwords._create()

    tables = [_VaultBase.metadata.tables[name] for name in _TABLES]
    for table in tables:
        table.create(op.get_bind())
    op.bulk_insert(tables[0], _default_rows())


def downgrade() -> None:
    """Drop every table, in the reverse order of creation."""
    from alembic import op

    from penzo._db._vault_migrations._tables import (
        _family,
        _formats,
        _ledger,
        _passwords,
        _profile,
    )

    for name in reversed(_TABLES):
        op.drop_table(name)
    _passwords._drop()
    _formats._drop()
    _family._drop()
    _ledger._drop()
    _profile._drop()
