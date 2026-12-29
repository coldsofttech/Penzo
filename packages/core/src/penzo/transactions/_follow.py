"""Carry a change to a transfer over to its other side."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from ._fee import _current_fee, _place_fee
from ._fx import _DIFFERENT_ONLY, _check_terms, _other_size
from ._transfers import _check_other, _is_paired, _owned, _partner

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from penzo.family._session import FamilySession

    from ._fx import _Terms

__all__: list[str] = []


def _follow(family: FamilySession, session: Session, row: Any, terms: _Terms) -> None:
    """Carry changes over to the other side, and place the fee. Imported values stay."""
    from ._errors import TransactionError

    _check_terms(terms)
    found = _partner(session, row)
    if found is None or row.transfer_received:
        if terms.has_fx:
            raise TransactionError("Only your own transfer has a fee or rate.")
        return
    other, line = found
    cross = other.currency != row.currency
    if not cross and terms.has_fx:
        raise TransactionError(_DIFFERENT_ONLY)
    made = other.transfer_received or _owned(family, session, other.account_id)
    changes: dict[str, object] = {}
    if other.statement_id is None and made and not _is_paired(session, row.transfer_id):
        changes["date"] = row.date
        if not cross or terms.amount is not None or terms.rate is not None:
            fee = terms.fee if terms.fee is not None else _current_fee(session, row, other)
            changes["amount_minor"] = _other_size(row, other.currency, terms, fee)
    elif terms.rate is not None:
        raise TransactionError("The other side's amount is locked, so give no rate.")
    changed = {k: v for k, v in changes.items() if getattr(other, k) != v}
    if changed:
        _check_other(family, session, other.account_id)
        for name, value in changed.items():
            setattr(other, name, value)
        line.amount_minor = other.amount_minor
    # Also moves the fee entry along with a changed date or amount.
    if cross and _place_fee(session, row, other, terms.fee) and row.amount_minor > 0:
        _check_other(family, session, other.account_id)
