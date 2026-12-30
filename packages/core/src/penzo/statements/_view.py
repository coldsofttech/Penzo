"""Who may open which statement file.

A file can cover several accounts, such as one PDF for an account and its pots, so it is opened
only by someone who can see every account it was imported into.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Collection

    from sqlalchemy.orm import Session

__all__: list[str] = []


def _viewable(session: Session, statement_ids: Collection[str], visible: set[str]) -> set[str]:
    """Return which statements have a file whose accounts are all in ``visible``."""
    from sqlalchemy import select

    from penzo._db._vault_migrations._tables._ledger_tables import _StatementRow

    if not statement_ids:
        return set()
    live = _StatementRow.deleted_at.is_(None), _StatementRow.original_ref.is_not(None)
    wanted = dict(
        session.execute(
            select(_StatementRow.id, _StatementRow.original_ref).where(
                _StatementRow.id.in_(statement_ids), *live
            )
        ).all()
    )
    used = session.execute(
        select(_StatementRow.original_ref, _StatementRow.account_id).where(
            _StatementRow.original_ref.in_(set(wanted.values())), *live
        )
    )
    hidden = {name for name, account_id in used if account_id not in visible}
    return {statement for statement, name in wanted.items() if name not in hidden}
