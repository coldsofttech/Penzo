"""Cleaning what is typed for a transaction."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

    from .._model import NewTransaction

__all__: list[str] = []


def _text(value: object, label: str, size: int, *, lines: bool = False) -> str | None:
    """Return trimmed text, or None when there is none. ``lines`` keeps line breaks."""
    from .._errors import TransactionError

    if value is None:
        return None
    if not isinstance(value, str):
        raise TransactionError(f"{label} must be text.")
    text = value.strip() if lines else " ".join(value.split())
    if len(text) > size:
        raise TransactionError(f"{label} can be at most {size} characters.")
    return text or None


def _day(value: object) -> date:
    from datetime import date, datetime

    from .._errors import TransactionError

    if not isinstance(value, date) or isinstance(value, datetime):
        raise TransactionError("A transaction needs a date.")
    return value


def _amount(value: object) -> int:
    from penzo.importers._rows._values import _LARGEST

    from .._errors import TransactionError

    if type(value) is not int or not 0 < abs(value) <= _LARGEST:
        raise TransactionError("A transaction needs an amount other than zero.")
    return value


def _checked(entry: NewTransaction) -> NewTransaction:
    """Return the transaction with its details checked and tidied."""
    from .._model import NewTransaction

    return NewTransaction(
        _day(entry.date),
        _amount(entry.amount_minor),
        _text(entry.description, "Description", 500),
        _text(entry.merchant, "Merchant", 60),
        entry.category_id,
        _text(entry.note, "Note", 500, lines=True),
        entry.currency,
    )
