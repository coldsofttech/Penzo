"""Regular payments and income in exports, read through the regular payments add-on."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from penzo._db._table import ExportTable, _amount

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

    from penzo.families import FamilySession

__all__: list[str] = []

_HEADERS = {
    "name": "Name",
    "category": "Category",
    "subcategory": "Sub-category",
    "account": "Account",
    "frequency": "How often",
    "next_due": "Next due",
    "status": "Status",
    "currency": "Currency",
    "amount": "Amount",
}
# The two lists, by the way the money goes.
_LISTS = (("out", "Regular payments"), ("in", "Regular income"))
_MOST_IDS = 5000


def _action(session: FamilySession, name: str) -> Callable[..., dict[str, Any]] | None:
    """Return an add-on's action, or ``None`` where it is not installed."""
    from penzo.addons._actions import _addon_actions

    return _addon_actions(session._families._host).get(name)


def _links(session: FamilySession, *, everyone: bool = False) -> dict[str, str] | None:
    """Return the payment each linked transaction belongs to, by transaction id.

    ``None`` means the add-on is not installed, so exports have no column for it.
    """
    action = _action(session, "regular-payments.links")
    if action is None:
        return None
    found = action(session, {"everyone": everyone})
    names = {each["id"]: each["name"] for each in found["payments"]}
    return {transaction: names[payment] for transaction, payment in found["links"].items()}


def _row(payment: Mapping[str, Any]) -> tuple[Any, ...]:
    import datetime as dt

    due = payment.get("pays_on")
    cells = {
        "name": payment["name"],
        "category": payment["category"],
        "subcategory": payment["subcategory"],
        "account": payment["account_name"],
        "frequency": payment["frequency"].capitalize(),
        "next_due": dt.date.fromisoformat(due) if due else "",
        "status": payment["status"].capitalize(),
        "currency": payment["currency"],
        "amount": _amount(payment["amount_minor"], payment["currency"]),
    }
    return tuple(cells[key] for key in _HEADERS)


def regular_payment_tables(
    session: FamilySession, request: Mapping[str, Any]
) -> tuple[tuple[str, ExportTable], ...]:
    """Return the regular payments and the regular income as two titled tables.

    ``request`` may hold ``ids``: the ones to include, in the order to list them.

    Raises:
        NotAllowedError: If the regular payments add-on is not installed.
        ValueError: If the request cannot be used.
    """
    from penzo.families import NotAllowedError

    ids = request.get("ids")
    if ids is not None and (
        not isinstance(ids, list)
        or len(ids) > _MOST_IDS
        or not all(isinstance(each, str) for each in ids)
    ):
        raise ValueError("That export request cannot be used.")
    action = _action(session, "regular-payments.list")
    if action is None:
        raise NotAllowedError("This needs Pro.")
    payments = action(session, {})["payments"]
    if ids is not None:
        by_id = {each["id"]: each for each in payments}
        payments = [by_id[each] for each in ids if each in by_id]
    return tuple(
        (
            title,
            ExportTable(
                keys=tuple(_HEADERS),
                headers=tuple(_HEADERS.values()),
                rows=tuple(_row(each) for each in payments if each["direction"] == way),
                totals=(),
            ),
        )
        for way, title in _LISTS
    )


def regular_payments_csv(session: FamilySession, request: Mapping[str, Any]) -> bytes:
    """Return both lists as one CSV, its first column naming the list each row is from.

    Raises:
        NotAllowedError: If the regular payments add-on is not installed.
        ValueError: If the request cannot be used.
    """
    from ._files._csv import to_csv

    tables = regular_payment_tables(session, request)
    return to_csv(
        ("List", *_HEADERS.values()),
        [(title, *row) for title, table in tables for row in table.rows],
    )
