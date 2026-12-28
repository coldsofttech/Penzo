"""Create the family database's tables, with the default categories.

Revision ID: 0001
Revises:
"""

from __future__ import annotations

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create every table, its indexes, the imported-values lock and the default categories."""
    from alembic import op

    from penzo._db._base import _VaultBase
    from penzo._db._vault_migrations._tables import (
        _family,
        _formats,
        _ledger,
        _passwords,
        _profile,
    )
    from penzo._db._vault_migrations._tables._category_tables import (
        _CategoryRow,
        _LearnedRow,
        _MerchantRow,
        _RuleRow,
    )
    from penzo.categories._seed import _default_rows

    _profile._create()
    _ledger._create()
    _family._create()
    _formats._create()
    _passwords._create()

    rows = (_CategoryRow, _MerchantRow, _RuleRow, _LearnedRow)
    tables = [_VaultBase.metadata.tables[row.__tablename__] for row in rows]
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

    for name in ("category_learned", "category_rule", "merchant", "category"):
        op.drop_table(name)
    _passwords._drop()
    _formats._drop()
    _family._drop()
    _ledger._drop()
    _profile._drop()
