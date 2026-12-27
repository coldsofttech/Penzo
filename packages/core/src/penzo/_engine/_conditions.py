"""Checking the conditions of a rule."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation

__all__: list[str] = []


def _amount(value: object) -> str | None:
    """Return the stored form of an amount limit, which is never negative."""
    from penzo.categories._errors import CategoryError

    if value is None or value == "":
        return None
    try:
        number = Decimal(str(value))
    except InvalidOperation:
        raise CategoryError("Amount must be a number.") from None
    if not number.is_finite() or not 0 <= number < Decimal("1e15"):
        raise CategoryError("Amount must be zero or more.")
    return f"{number:f}"


def _conditions(
    merchant: str | None, text: str | None, min_amount: object, max_amount: object
) -> dict[str, str | None]:
    """Return the stored conditions of a rule, which needs a merchant or some text."""
    from penzo.categories._errors import CategoryError

    values = {
        "merchant": (merchant or "").strip() or None,
        "text": (text or "").strip() or None,
        "min_amount": _amount(min_amount),
        "max_amount": _amount(max_amount),
    }
    if values["merchant"] is None and values["text"] is None:
        raise CategoryError("A rule needs a merchant or some text to look for.")
    if len(values["merchant"] or "") > 60 or len(values["text"] or "") > 100:
        raise CategoryError("The merchant or text is too long.")
    low, high = values["min_amount"], values["max_amount"]
    if low is not None and high is not None and Decimal(low) > Decimal(high):
        raise CategoryError("The lowest amount is above the highest.")
    return values
