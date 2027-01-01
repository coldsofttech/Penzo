"""Giving a year to dates written without one, such as ``12 Jan``."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

__all__: list[str] = []


# A date written in full. A two-digit year must not be the start of an amount, as in "12 Jan 45.00".
_FULL = (
    r"(?<![\d/.\-])(?:\d{1,2}([/.\-])\d{1,2}\1(?:\d{4}|\d{2})|\d{4}-\d{2}-\d{2}"
    r"|\d{1,2}([ \-])[A-Za-z]{3,9}\2(?:\d{4}|\d{2})"
    r"|[A-Za-z]{3,9} \d{1,2},? \d{4})(?![\d/\-]|[.,]\d)"
)


def _parsed(text: str, formats: tuple[str, ...]) -> date | None:
    from .._rows._values import _date

    return next((found for each in formats if (found := _date(text, each))), None)


def _latest_date(text: str, month_first: bool) -> date | None:
    """Return the latest full date written anywhere in the statement."""
    import re

    from ..._config import _IMPORTERS_FILE, _load_table

    dates = _load_table(_IMPORTERS_FILE, "dates")
    numeric = dates["month_first" if month_first else "day_first"]
    formats = (*numeric, *dates["unambiguous"], *dates["month_named"])
    found = (each.group().replace(",", "") for each in re.finditer(_FULL, text))
    return max((each for value in found if (each := _parsed(value, formats))), default=None)


def _yearless(text: str, month_first: bool) -> tuple[int, int] | None:
    """Return the month and day of a date written without a year, or None for anything else."""
    parts = text.replace("-", " ").replace("/", " ").replace(".", " ").split()
    if len(parts) != 2:
        return None
    first, second = parts
    formats: tuple[str, ...]
    if first.isdigit() and second.isdigit():
        day, month = (second, first) if month_first else (first, second)
        formats = ("%d %m %Y",)
    else:
        day, month = (first, second) if first.isdigit() else (second, first)
        formats = ("%d %b %Y", "%d %B %Y")
    # A leap year, so 29 February reads before its real year is known.
    found = _parsed(f"{day} {month} 2000", formats)
    return None if found is None else (found.month, found.day)


def _end_month(months: set[int]) -> int:
    """Return the statement's last month. One with both early and late months runs over New Year."""
    early = {month for month in months if month <= 6}
    return max(early) if early and max(months) - min(months) > 6 else max(months)


def _add_years(
    columns: list[str], rows: list[list[str]], text: str, month_first: bool, year: int | None
) -> None:
    """Rewrite yearless dates in the date columns as ``YYYY-MM-DD``.

    The year comes from the latest full date in ``text``, or else ``year``, the year the
    statement ends in. A month after the statement's last one belongs to the year before.

    Raises:
        YearRequiredError: If a date needs a year and neither gives one.
    """
    from .._errors import YearRequiredError

    cells = [
        (row, at, found)
        for at, name in enumerate(columns)
        if "date" in name.casefold()
        for row in rows
        if (found := _yearless(row[at], month_first))
    ]
    if not cells:
        return
    end = _latest_date(text, month_first)
    if end is not None:
        last_year, last_month = end.year, end.month
    elif year is not None:
        last_year, last_month = year, _end_month({month for _, _, (month, _) in cells})
    else:
        raise YearRequiredError("This statement's dates have no year. Choose the year it ends in.")
    for row, at, (month, day) in cells:
        row[at] = f"{last_year if month <= last_month else last_year - 1:04d}-{month:02d}-{day:02d}"
