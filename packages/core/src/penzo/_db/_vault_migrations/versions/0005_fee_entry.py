"""Record a transfer's fee as its own entry, linked to the side that sends.

The entry is left out of balances and totals: the sending amount already includes the fee.

Revision ID: 0005
Revises: 0004
"""

from __future__ import annotations

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Add the link and the FX fee category, and turn each stored fee into an entry."""
    import sqlalchemy as sa
    from alembic import op

    _add_category()
    op.add_column("txn", sa.Column("fee_of_id", sa.String(36), nullable=True))
    op.create_index("ix_txn_fee_of_id", "txn", ["fee_of_id"])
    _move_fees()
    op.drop_column("txn", "fee_minor")


def downgrade() -> None:
    """Put each fee back on its sending side, and drop the entries."""
    import sqlalchemy as sa
    from alembic import op

    op.add_column("txn", sa.Column("fee_minor", sa.BigInteger(), nullable=True))
    op.execute(
        "UPDATE txn SET fee_minor = (SELECT -fee.amount_minor FROM txn AS fee "
        "WHERE fee.fee_of_id = txn.id AND fee.deleted_at IS NULL)"
    )
    op.execute("DELETE FROM txn_line WHERE txn_id IN (SELECT id FROM txn WHERE fee_of_id NOTNULL)")
    op.execute("DELETE FROM txn WHERE fee_of_id IS NOT NULL")
    op.drop_index("ix_txn_fee_of_id", "txn")
    op.drop_column("txn", "fee_of_id")


def _add_category() -> None:
    """Add the shipped FX fee subcategory, which a new family already has."""
    import sqlalchemy as sa
    from alembic import op

    from penzo._db._types import _UtcDateTime
    from penzo.categories._seed import _default_rows, _key_id

    wanted = _key_id("transfers.fx_fee")
    (values,) = [row for row in _default_rows() if row["id"] == wanted]
    columns = [
        sa.column(name, _UtcDateTime()) if name == "created_at" else sa.column(name)
        for name in values
    ]
    insert = sa.insert(sa.table("category", *columns)).values(**values)
    op.execute(insert.prefix_with("OR IGNORE"))


def _move_fees() -> None:
    import sqlalchemy as sa
    from alembic import op

    from penzo.categories._seed import _key_id
    from penzo.data import new_id

    connection = op.get_bind()
    found = connection.execute(
        sa.text("SELECT id FROM txn WHERE fee_minor > 0 AND deleted_at IS NULL")
    )
    for (sender,) in found.fetchall():
        entry = {"id": new_id(), "sender": sender}
        connection.execute(
            sa.text(
                "INSERT INTO txn (id, created_at, account_id, date, description, "
                "amount_minor, currency, fee_of_id) SELECT :id, created_at, account_id, date, "
                "'FX fee', -fee_minor, currency, id FROM txn WHERE id = :sender"
            ),
            entry,
        )
        connection.execute(
            sa.text(
                "INSERT INTO txn_line (id, txn_id, amount_minor, currency, category_id) "
                "SELECT :line, id, amount_minor, currency, :category FROM txn WHERE id = :id"
            ),
            {"id": entry["id"], "line": new_id(), "category": _key_id("transfers.fx_fee")},
        )
