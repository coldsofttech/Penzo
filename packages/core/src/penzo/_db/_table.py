"""The transaction view as a table: every row that matches, with the columns chosen."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Mapping

    from penzo.families import FamilySession
    from penzo.transactions import Transaction, TransactionFilter

__all__: list[str] = []

_HEADERS = {
    "date": "Date",
    "merchant": "Merchant",
    "description": "Description",
    "category": "Category",
    "subcategory": "Sub-category",
    "account": "Account",
    "note": "Notes",
    "regular_payment": "Regular payment",
    "currency": "Currency",
    "amount": "Amount",
}
_DEFAULT = ("date", "category", "account", "amount")
_DATES = ("date_from", "date_to")
_TEXTS = ("search", "account_id", "category_id", "merchant", "min_amount", "max_amount")
_FLAGS = ("uncategorised", "no_merchant")
_PAGE = 500


@dataclass(frozen=True)
class ExportTable:
    """Columns and rows to write out, with money in and out for each currency.

    ``keys`` name the columns and ``headers`` title them. A row holds a ``date`` for the date,
    a ``Decimal`` for the amount and text for the rest. ``totals`` holds
    ``(currency, money in, money out)``, both as positive amounts.
    """

    keys: tuple[str, ...]
    headers: tuple[str, ...]
    rows: tuple[tuple[Any, ...], ...] = field(repr=False)
    totals: tuple[tuple[str, Any, Any], ...] = field(repr=False)


def _wanted(filters: Mapping[str, Any]) -> TransactionFilter:
    """Return the filter a request asks for, refusing what is not a filter."""
    import datetime as dt

    from penzo.transactions import TransactionError, TransactionFilter

    given: dict[str, Any] = {}
    for name, value in filters.items():
        if value is None or value == "" or value is False:
            continue
        if name in _DATES and isinstance(value, str):
            try:
                value = dt.date.fromisoformat(value)
            except ValueError:
                raise TransactionError("Give dates as yyyy-mm-dd.") from None
        allowed = (
            (name in _DATES and isinstance(value, dt.date))
            or (name in _TEXTS and isinstance(value, str))
            or (name in _FLAGS and value is True)
            or (name == "direction" and value in ("in", "out"))
        )
        if not allowed:
            raise TransactionError("That filter cannot be used.")
        given[name] = value
    return TransactionFilter(**given)


def _columns(chosen: object, *, regular: bool) -> tuple[str, ...]:
    """Return the chosen columns in the table's order; the currency is always among them."""
    picked = set(chosen) & set(_HEADERS) if isinstance(chosen, list | tuple) else set()
    picked = picked or set(_DEFAULT)
    # The table shows one Details column until either of these is picked: export both.
    if not picked & {"merchant", "description"}:
        picked |= {"merchant", "description"}
    # The table's one Category column holds both names: export them apart.
    if "category" in picked:
        picked.add("subcategory")
    picked.add("currency")
    # Only the regular payments add-on knows it, so it is not one to pick.
    picked.discard("regular_payment")
    if regular:
        picked.add("regular_payment")
    return tuple(key for key in _HEADERS if key in picked)


def _amount(minor: int, currency: str) -> Any:
    from decimal import Decimal

    from penzo.money._currency import _exponent

    return Decimal(minor).scaleb(-_exponent(currency))


def _cell(each: Transaction, key: str) -> Any:
    parent, _, child = each.category_name.partition(" / ")
    if key == "amount":
        return _amount(each.amount_minor, each.currency)
    if key == "category":
        return parent
    if key == "subcategory":
        return child
    if key == "account":
        return each.account_name
    return getattr(each, key) or ""


def _all_transactions(
    session: FamilySession,
    wanted: TransactionFilter | None = None,
    *,
    sort: str = "date",
    descending: bool = True,
    everyone: bool = False,
) -> tuple[list[Transaction], Any]:
    """Return every transaction that matches, with the totals by currency."""
    found: list[Transaction] = []
    page = 1
    while True:
        answer = session.transactions.list(
            wanted,
            page=page,
            page_size=_PAGE,
            sort=sort,
            descending=descending,
            everyone=everyone,
        )
        found.extend(answer.items)
        if not answer.items or len(found) >= answer.total_count:
            return found, answer.totals
        page += 1


def transaction_table(session: FamilySession, request: Mapping[str, Any]) -> ExportTable:
    """Return the transaction view a request describes, all its pages together.

    ``request`` may hold ``filters``, ``columns``, ``sort``, ``descending`` and ``everyone``,
    which only the admin gets.

    Raises:
        TransactionError: If a filter or the sort is not allowed.
    """
    from penzo.transactions import TransactionError

    filters = request.get("filters") or {}
    sort = request.get("sort") or "date"
    if not isinstance(filters, dict) or not isinstance(sort, str):
        raise TransactionError("That export request cannot be used.")
    found, totals = _all_transactions(
        session,
        _wanted(filters),
        sort=sort,
        descending=request.get("descending") is not False,
        everyone=request.get("everyone") is True,
    )
    from penzo.exports._regular import _links

    linked = _links(session, everyone=request.get("everyone") is True)
    keys = _columns(request.get("columns"), regular=linked is not None)
    return ExportTable(
        keys=keys,
        headers=tuple(_HEADERS[key] for key in keys),
        rows=tuple(
            tuple(
                (linked or {}).get(each.id, "") if key == "regular_payment" else _cell(each, key)
                for key in keys
            )
            for each in found
        ),
        totals=tuple(
            (
                total.currency,
                abs(_amount(total.money_in_minor, total.currency)),
                abs(_amount(total.money_out_minor, total.currency)),
            )
            for total in totals
        ),
    )
