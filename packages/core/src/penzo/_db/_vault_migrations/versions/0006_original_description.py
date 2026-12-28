"""Keep a statement's wording when a description is overridden.

Revision ID: 0006
Revises: 0005
"""

from __future__ import annotations

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None

_LOCKED = ("id", "account_id", "statement_id", "date", "amount_minor", "currency")
# The statement's wording, wherever it is held. It never changes once imported.
_WORDING = "COALESCE({row}.original_description, {row}.description, '')"


def _lock(columns: tuple[str, ...], changed: str) -> None:
    """Replace the trigger that locks what a statement said."""
    from alembic import op

    op.execute("DROP TRIGGER txn_lock_imported")
    op.execute(
        f"CREATE TRIGGER txn_lock_imported BEFORE UPDATE OF {', '.join(columns)} ON txn "
        f"WHEN OLD.statement_id IS NOT NULL AND ({changed}) "
        "BEGIN SELECT RAISE(ABORT, 'Imported transaction values are locked.'); END"
    )


def _differs(columns: tuple[str, ...]) -> str:
    return " OR ".join(f"NEW.{column} IS NOT OLD.{column}" for column in columns)


def upgrade() -> None:
    """Add the column for the bank's description, and lock that instead of what is shown."""
    import sqlalchemy as sa
    from alembic import op

    op.add_column("txn", sa.Column("original_description", sa.String(500), nullable=True))
    wording = f"{_WORDING.format(row='NEW')} IS NOT {_WORDING.format(row='OLD')}"
    _lock(
        (*_LOCKED, "description", "original_description"),
        f"{_differs(_LOCKED)} OR {wording}",
    )


def downgrade() -> None:
    """Put the bank's wording back before forgetting it."""
    from alembic import op

    # Restoring the wording passes the lock, as it is the same wording.
    op.execute(
        "UPDATE txn SET description = original_description, original_description = NULL "
        "WHERE original_description IS NOT NULL"
    )
    before = (*_LOCKED, "description")
    _lock(before, _differs(before))
    op.drop_column("txn", "original_description")
