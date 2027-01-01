"""Writing one new transaction."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from penzo._engine import _Categoriser
    from penzo.accounts import Account
    from penzo.families import FamilySession

    from .._model import NewTransaction

__all__: list[str] = []


def _insert(
    family: FamilySession,
    session: Session,
    account: Account,
    categorise: _Categoriser,
    entry: NewTransaction,
    category_id: str | None,
    currency: str | None = None,
) -> tuple[Any, Any]:
    """Write one checked transaction, and return its row and its line."""
    from decimal import Decimal

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow, _TxnRow
    from penzo.data._helpers import new_id, utc_now
    from penzo.money._currency import _exponent

    from .._currency import _chosen_currency
    from .._transfers._rule_link import _pair_existing

    code = _chosen_currency(family, account, currency)
    text, shop = entry.description, entry.merchant
    size = Decimal(entry.amount_minor).scaleb(-_exponent(code))
    guess = categorise(text or shop or "", size, account.id, typed=True, shop=shop, when=entry.date)
    row = _TxnRow(
        id=new_id(),
        created_at=utc_now(),
        account_id=account.id,
        date=entry.date,
        description=text,
        merchant=shop or (guess.merchant[:60] or None),
        amount_minor=entry.amount_minor,
        currency=code,
    )
    session.add(row)
    session.flush()
    line = _TxnLineRow(
        id=new_id(),
        txn_id=row.id,
        amount_minor=entry.amount_minor,
        currency=code,
        category_id=(category_id or guess.category_id) or None,
        note=entry.note,
        reason="You chose it" if category_id else guess.reason[:200],
        chosen=bool(category_id),
        needs_review=not category_id and guess.review,
    )
    session.add(line)
    if not category_id and guess.transfer_account_id:
        _pair_existing(family, session, row, line, guess.transfer_account_id)
    return row, line
