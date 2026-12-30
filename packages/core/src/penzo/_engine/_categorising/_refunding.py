"""Money back from a shop takes the category of what was bought there."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date
    from decimal import Decimal

    from sqlalchemy.orm import Session

    from penzo.families import FamilySession

__all__: list[str] = []


def _refunded(
    family: FamilySession,
    session: Session,
    merchant: str,
    account_id: str,
    amount: Decimal,
    when: date | None,
) -> str | None:
    """Return the category a licensed add-on gives money back from a merchant."""
    from sqlalchemy import select

    from penzo._config._files import _LIMITS_FILE
    from penzo._config._loader import _load_table
    from penzo._db._vault_migrations._tables._ledger_tables import (
        _AccountRow,
        _TxnLineRow,
        _TxnRow,
    )
    from penzo.addons._asked import _asked
    from penzo.money._currency import _exponent

    owner = select(_AccountRow.profile_id).where(_AccountRow.id == account_id).scalar_subquery()
    query = (
        select(_TxnRow.amount_minor, _TxnRow.currency, _TxnRow.date, _TxnLineRow.category_id)
        .join(_TxnLineRow, _TxnLineRow.txn_id == _TxnRow.id)
        .join(_AccountRow, _AccountRow.id == _TxnRow.account_id)
        .where(
            _AccountRow.profile_id == owner,
            _TxnRow.merchant == merchant,
            _TxnRow.amount_minor < 0,
            _TxnRow.transfer_id.is_(None),
        )
        .order_by(_TxnRow.date.desc())
        .limit(_load_table(_LIMITS_FILE, "most")["refund_purchases"])
    )
    purchases = [
        {
            "amount": -paid.amount_minor * 10 ** -_exponent(paid.currency),
            "date": paid.date,
            "category_id": paid.category_id,
        }
        for paid in session.execute(query)
    ]
    if not purchases:
        return None
    asked = {"amount": amount, "date": when}
    answer: str | None = _asked(family, "refund_category", asked, purchases)
    return answer
