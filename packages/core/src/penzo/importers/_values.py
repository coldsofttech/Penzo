"""Turning a file's text into dates and amounts."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

__all__: list[str] = []

_DAY_FIRST = ("%d/%m/%Y", "%d/%m/%y", "%d-%m-%Y", "%d-%m-%y", "%d.%m.%Y")
_MONTH_FIRST = ("%m/%d/%Y", "%m/%d/%y", "%m-%d-%Y")
_UNAMBIGUOUS = ("%Y-%m-%d", "%d %b %Y", "%d-%b-%Y", "%d %B %Y", "%d %b %y", "%d-%b-%y", "%Y/%m/%d")
# SQLite holds 64-bit integers; this leaves room to add amounts up.
_LARGEST = 10**15


def _short_months(text: str) -> str:
    """Return ``text`` with ``Sept`` as ``Sep``, the only short form ``strptime`` knows."""
    import re

    return re.sub(r"(?i)(?<![a-z])(sep)t(?![a-z])", r"\1", text)


def _date(text: str, date_format: str) -> date | None:
    from datetime import datetime

    try:
        value = datetime.strptime(_short_months(text.strip()), date_format).date()
    except ValueError:
        return None
    return value if 1900 <= value.year <= 2200 else None


def _date_format(values: Iterable[str], month_first: bool) -> str | None:
    """Return the format that reads the most values, preferring the account country's order."""
    seen = [value for value in values if value][:500]
    ordered = (_MONTH_FIRST, _DAY_FIRST) if month_first else (_DAY_FIRST, _MONTH_FIRST)
    formats = (*ordered[0], *_UNAMBIGUOUS, *ordered[1])
    scores = {f: sum(_date(value, f) is not None for value in seen) for f in formats}
    best = max(formats, key=scores.__getitem__)
    return best if scores[best] else None


def _decimal_mark(values: Iterable[str]) -> str:
    """Return ``,`` when amounts end in a comma and one or two digits, else ``.``."""
    import re

    commas = dots = 0
    for value in values:
        match = re.search(r"([.,])\d{1,2}\D*$", value)
        if match:
            commas += match[1] == ","
            dots += match[1] == "."
    return "," if commas > dots else "."


# Not the end of a currency code, such as the D of ``USD``.
_DIRECTION = r"(?<![A-Z])(CR|DR|C|D)\.?$"


def _says_direction(text: str) -> bool:
    """Whether a ``CR``, ``DR``, ``C`` or ``D`` suffix already says which way the money went."""
    import re

    return re.search(_DIRECTION, text.strip().upper()) is not None


def _amount(text: str, decimal: str, currency: str) -> int | None:
    """Return the signed minor units, or None when the text is not an amount.

    Brackets, a minus sign either side and a ``DR`` or ``D`` suffix mean negative; ``CR`` or ``C``
    means positive.
    """
    import re

    from penzo.money import Money, MoneyError

    value = text.strip().upper().replace("\u2212", "-")
    suffix = re.search(_DIRECTION, value)
    if suffix:
        value = value[: suffix.start()]
    value = re.sub(rf"{currency}|RS\.?|[£$€₹¥\s'+]", "", value)
    negative = value.startswith("(") and value.endswith(")")
    if negative:
        value = value[1:-1]
    if value.startswith("-") or value.endswith("-"):
        negative, value = True, value.strip("-")
    value = value.replace("." if decimal == "," else ",", "").replace(decimal, ".")
    if value.startswith("."):
        value = f"0{value}"
    try:
        minor = Money.from_string(value, currency).minor_units
    except MoneyError:
        return None
    if not 0 <= minor <= _LARGEST:
        return None
    if suffix:
        negative = suffix[1].startswith("D")
    return -minor if negative else minor
