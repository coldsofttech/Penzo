"""Turning a filter into query conditions."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from penzo.family._session import FamilySession

    from ._model import TransactionFilter

__all__: list[str] = []


def _uncategorised() -> str:
    from penzo.categories._seed import _key_id

    return _key_id("other.uncategorised")


def _size(value: object, currency: str) -> int:
    """Return an amount's size in minor units of a currency."""
    from decimal import Decimal, InvalidOperation

    from penzo.money._currency import _exponent

    from ._errors import TransactionError

    try:
        number = Decimal(str(value))
        if not number.is_finite() or not 0 <= number <= 10**13:
            raise InvalidOperation
    except InvalidOperation:
        raise TransactionError("Amounts to filter by must be zero or more.") from None
    return int(number.scaleb(_exponent(currency)))


def _amounts(wanted: TransactionFilter, currencies: list[str]) -> list[Any]:
    from sqlalchemy import and_, false, func, or_

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow

    if wanted.min_amount is None and wanted.max_amount is None:
        return []
    size = func.abs(_TxnRow.amount_minor)
    each = []
    for currency in currencies:
        parts = [_TxnRow.currency == currency]
        if wanted.min_amount is not None:
            parts.append(size >= _size(wanted.min_amount, currency))
        if wanted.max_amount is not None:
            parts.append(size <= _size(wanted.max_amount, currency))
        each.append(and_(*parts))
    return [or_(false(), *each)]


def _direction(direction: str | None, everyone: bool) -> list[Any]:
    from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow

    from ._errors import TransactionError
    from ._read import _counted

    if direction is None:
        return []
    if direction not in ("in", "out"):
        raise TransactionError('The direction to filter by must be "in" or "out".')
    amount = _TxnRow.amount_minor
    return [_counted(everyone), amount > 0 if direction == "in" else amount < 0]


def _conditions(
    wanted: TransactionFilter,
    currencies: list[str],
    family: FamilySession,
    *,
    everyone: bool = False,
) -> list[Any]:
    """Return the conditions of a filter, over transactions joined to their line."""
    from sqlalchemy import func, or_, select

    from penzo._db._vault_migrations._tables._category_tables import _CategoryRow
    from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow, _TxnRow
    from penzo._engine._categorise import _OTHER_MERCHANT

    from ._search import _search

    found: list[Any] = _amounts(wanted, currencies)
    found += _search(wanted.search, currencies, family)
    found += _direction(wanted.direction, everyone)
    chosen = func.coalesce(_TxnLineRow.category_id, _uncategorised())
    if wanted.uncategorised:
        found.append(chosen == _uncategorised())
    if wanted.no_merchant:
        found.append(func.coalesce(_TxnRow.merchant, "").in_(("", _OTHER_MERCHANT)))
    if wanted.date_from is not None:
        found.append(_TxnRow.date >= wanted.date_from)
    if wanted.date_to is not None:
        found.append(_TxnRow.date <= wanted.date_to)
    if wanted.account_id:
        found.append(_TxnRow.account_id == wanted.account_id)
    if wanted.merchant:
        found.append(func.lower(_TxnRow.merchant) == func.lower(wanted.merchant))
    if wanted.category_id:
        within = select(_CategoryRow.id).where(
            or_(_CategoryRow.id == wanted.category_id, _CategoryRow.parent_id == wanted.category_id)
        )
        found.append(chosen.in_(within))
    return found
