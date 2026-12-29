"""Reading a search word as an amount or as part of a date."""

from __future__ import annotations

from typing import Any

__all__: list[str] = []

_MONTHS = (
    "january",
    "february",
    "march",
    "april",
    "may",
    "june",
    "july",
    "august",
    "september",
    "october",
    "november",
    "december",
)


def _month(word: str) -> int | None:
    """Return the month a word names, in full or shortened to three letters or more."""
    name = word.casefold().rstrip(".,")
    if len(name) < 3:
        return None
    return next((n for n, full in enumerate(_MONTHS, 1) if full.startswith(name)), None)


def _amounts_of(word: str, currencies: list[str]) -> list[tuple[str, int]]:
    """Return the sizes in minor units a word stands for, such as ``£1,200.50``."""
    import re
    from decimal import Decimal

    from penzo.money._currency import _exponent

    plain = re.sub(r"[£$€₹,]", "", word).lstrip("+-")
    if not re.fullmatch(r"[0-9]{1,13}(\.[0-9]+)?", plain):
        return []
    sizes = ((each, Decimal(plain).scaleb(_exponent(each))) for each in currencies)
    return [(currency, int(size)) for currency, size in sizes if size == int(size)]


def _date_of(word: str, *, month_named: bool) -> list[dict[str, int]]:
    """Return the dates a word can mean, each as the parts that must match.

    A day or month before the year is read day first, unless only month first is a date.
    A bare number is a day of the month only when the search also names a month.
    """
    import re

    if named := _month(word):
        return [{"month": named}]
    if found := re.fullmatch(r"([0-9]{4})-([0-9]{1,2})(?:-([0-9]{1,2}))?", word):
        year, month, day = found.groups()
        return _valid(year, month, day)
    if found := re.fullmatch(r"([0-9]{1,2})([/.-])([0-9]{1,2})\2([0-9]{4}|[0-9]{2})", word):
        first, _, second, year = found.groups()
        year = year if len(year) == 4 else f"20{year}"
        return _valid(year, second, first) or _valid(year, first, second)
    if found := re.fullmatch(r"([0-9]{1,2})/([0-9]{4})", word):
        return _valid(found[2], found[1], None)
    if found := re.fullmatch(r"([0-9]{1,2})/([0-9]{1,2})", word):
        return _valid(None, found[2], found[1]) or _valid(None, found[1], found[2])
    if re.fullmatch(r"(19|20)[0-9]{2}", word):
        return [{"year": int(word)}]
    day = re.fullmatch(r"([0-9]{1,2})(st|nd|rd|th)?,?", word.casefold())
    if month_named and day and 1 <= int(day[1]) <= 31:
        return [{"day": int(day[1])}]
    return []


def _valid(year: str | None, month: str, day: str | None) -> list[dict[str, int]]:
    """Return the parts of a date, or nothing when there is no such date."""
    from datetime import date

    parts: dict[str, Any] = {"year": year, "month": month, "day": day}
    found = {name: int(value) for name, value in parts.items() if value is not None}
    try:
        date(found.get("year", 2000), found["month"], found.get("day", 1))
    except ValueError:
        return []
    return [found]
