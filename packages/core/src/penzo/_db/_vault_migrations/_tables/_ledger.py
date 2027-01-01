"""Accounts, imports and transactions, with imported values locked."""

from __future__ import annotations

from typing import Any

import sqlalchemy as sa
from alembic import op

from penzo._db._types import _UtcDateTime

_LOCKED = ("id", "account_id", "statement_id", "date", "amount_minor", "currency")
# The statement's wording, wherever it is held. It never changes once imported.
_WORDING = "COALESCE({row}.original_description, {row}.description, '')"
_IDENTIFIERS = {
    "account_number": 34,
    "sort_code": 6,
    "ifsc": 11,
    "routing_number": 9,
    "card_ending": 5,
    "email": 254,
}


def _record() -> list[sa.Column[Any]]:
    return [
        sa.Column("id", sa.String(36), nullable=False),
        sa.Column("created_at", _UtcDateTime(), nullable=False),
        sa.Column("deleted_at", _UtcDateTime(), nullable=True),
    ]


def _link(table: str, column: str, target: str) -> sa.ForeignKeyConstraint:
    return sa.ForeignKeyConstraint([column], [f"{target}.id"], name=f"fk_{table}_{column}_{target}")


def _table(name: str, *items: sa.schema.SchemaItem) -> None:
    op.create_table(name, *items, sa.PrimaryKeyConstraint("id", name=f"pk_{name}"))


def _index(table: str, *columns: str) -> None:
    op.create_index(f"ix_{table}_{'_'.join(columns)}", table, list(columns))


def _account() -> None:
    _table(
        "account",
        *_record(),
        sa.Column("profile_id", sa.String(36), nullable=False),
        sa.Column("name", sa.String(60), nullable=False),
        sa.Column("institution", sa.String(60), nullable=True),
        sa.Column("type", sa.String(11), nullable=False),
        sa.Column("currency", sa.String(3), nullable=False),
        sa.Column("closed_at", _UtcDateTime(), nullable=True),
        # When the account was transferred to its owner, so it queues behind their own.
        sa.Column("held_since", _UtcDateTime(), nullable=True),
        # Identifiers for matching statements to accounts.
        *(sa.Column(name, sa.String(size), nullable=True) for name, size in _IDENTIFIERS.items()),
        sa.Column("country", sa.String(2), nullable=False, server_default="GB"),
        # The balance the owner typed, as at the end of that day.
        sa.Column("opening_minor", sa.BigInteger(), nullable=True),
        sa.Column("opening_date", sa.Date(), nullable=True),
        _link("account", "profile_id", "profile"),
    )
    _index("account", "profile_id")


def _create() -> None:
    _account()
    _table(
        "import_batch",
        *_record(),
        sa.Column("account_id", sa.String(36), nullable=False),
        _link("import_batch", "account_id", "account"),
    )
    _index("import_batch", "account_id")
    _table(
        "statement",
        *_record(),
        sa.Column("account_id", sa.String(36), nullable=False),
        sa.Column("import_batch_id", sa.String(36), nullable=False),
        sa.Column("file_name", sa.String(255), nullable=False),
        sa.Column("file_sha256", sa.String(64), nullable=False),
        sa.Column("original_ref", sa.String(255), nullable=True),
        sa.Column("period_start", sa.Date(), nullable=True),
        sa.Column("period_end", sa.Date(), nullable=True),
        _link("statement", "account_id", "account"),
        _link("statement", "import_batch_id", "import_batch"),
    )
    _index("statement", "account_id")
    _index("statement", "import_batch_id")
    _table(
        "txn",
        *_record(),
        sa.Column("account_id", sa.String(36), nullable=False),
        sa.Column("statement_id", sa.String(36), nullable=True),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("description", sa.String(500), nullable=True),
        sa.Column("amount_minor", sa.BigInteger(), nullable=False),
        sa.Column("currency", sa.String(3), nullable=False),
        # The bank's own ID for the transaction, to find duplicates by.
        sa.Column("external_id", sa.String(100), nullable=True),
        sa.Column("merchant", sa.String(60), nullable=True),
        # Shared by the two sides of a transfer between accounts.
        sa.Column("transfer_id", sa.String(36), nullable=True),
        sa.Column("transfer_received", sa.Boolean(), nullable=False, server_default="0"),
        # The bank's wording, kept when the description is overridden.
        sa.Column("original_description", sa.String(500), nullable=True),
        # On a fee entry, the sending side of the transfer it belongs to.
        sa.Column("fee_of_id", sa.String(36), nullable=True),
        _link("txn", "account_id", "account"),
        _link("txn", "statement_id", "statement"),
    )
    _index("txn", "statement_id")
    _index("txn", "account_id", "date")
    # Newest first is how transactions are paged.
    _index("txn", "date", "id")
    _index("txn", "transfer_id")
    _index("txn", "fee_of_id")
    _table(
        "txn_line",
        sa.Column("id", sa.String(36), nullable=False),
        sa.Column("txn_id", sa.String(36), nullable=False),
        sa.Column("amount_minor", sa.BigInteger(), nullable=False),
        sa.Column("currency", sa.String(3), nullable=False),
        sa.Column("note", sa.String(500), nullable=True),
        # No foreign key: categories are created after the ledger.
        sa.Column("category_id", sa.String(36), nullable=True),
        sa.Column("reason", sa.String(200), nullable=True),
        sa.Column("chosen", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("needs_review", sa.Boolean(), nullable=False, server_default=sa.false()),
        _link("txn_line", "txn_id", "txn"),
    )
    _index("txn_line", "txn_id")
    _index("txn_line", "category_id")
    # A migration that rebuilds txn (batch mode) drops this trigger and must create it again.
    changed = " OR ".join(f"NEW.{column} IS NOT OLD.{column}" for column in _LOCKED)
    wording = f"{_WORDING.format(row='NEW')} IS NOT {_WORDING.format(row='OLD')}"
    columns = (*_LOCKED, "description", "original_description")
    op.execute(
        f"CREATE TRIGGER txn_lock_imported BEFORE UPDATE OF {', '.join(columns)} ON txn "
        f"WHEN OLD.statement_id IS NOT NULL AND ({changed} OR {wording}) "
        "BEGIN SELECT RAISE(ABORT, 'Imported transaction values are locked.'); END"
    )


def _drop() -> None:
    for table in ("txn_line", "txn", "statement", "import_batch", "account"):
        op.drop_table(table)
