"""The statements imported into an account."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date, datetime

    from penzo.families import FamilySession

__all__ = ["StatementRecord"]


@dataclass(frozen=True)
class StatementRecord:
    """One statement imported into an account, and what is left of it.

    Attributes:
        file_name: The name it was imported under.
        imported_at: When it was imported, in UTC.
        period_start: The date of its first saved transaction.
        period_end: The date of its last saved transaction.
        transactions: How many of its transactions are left.
        transaction_id: One of them, to open or undo the statement by.
        has_file: Whether its file was kept and the signed-in profile may see it.
    """

    id: str
    file_name: str = field(repr=False)
    imported_at: datetime
    period_start: date | None
    period_end: date | None
    transactions: int
    transaction_id: str
    has_file: bool


def _history(family: FamilySession, account_id: str) -> tuple[StatementRecord, ...]:
    """Return an account's statements, the latest period first.

    The admin can list any account's. Others can list only their own.
    """
    from sqlalchemy import func, select

    from penzo._db._vault_migrations._tables._ledger_tables import _StatementRow, _TxnRow
    from penzo.data._helpers import parse_id
    from penzo.importers import StatementError

    from ._view import _viewable

    listed = family.accounts.list(include_closed=True, everyone=family.is_admin)
    visible = {each.id for each in listed}
    wanted = parse_id(account_id)
    if wanted not in visible:
        raise StatementError("There are no statements to show for this account.")
    query = (
        select(_StatementRow, func.count(_TxnRow.id), func.min(_TxnRow.id))
        .join(_TxnRow, _TxnRow.statement_id == _StatementRow.id)
        .where(
            _StatementRow.account_id == wanted,
            _StatementRow.deleted_at.is_(None),
            _TxnRow.deleted_at.is_(None),
        )
        .group_by(_StatementRow.id)
        .order_by(_StatementRow.period_end.desc(), _StatementRow.created_at.desc())
    )
    with family._sessions()() as session:
        found = session.execute(query).all()
        kept = _viewable(session, [row.id for row, _, _ in found], visible)
    return tuple(
        StatementRecord(
            id=row.id,
            file_name=row.file_name,
            imported_at=row.created_at,
            period_start=row.period_start,
            period_end=row.period_end,
            transactions=count,
            transaction_id=first,
            has_file=row.id in kept,
        )
        for row, count, first in found
    )
