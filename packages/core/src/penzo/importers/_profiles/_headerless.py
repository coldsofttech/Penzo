"""Recognising a file that has no heading row, from what its lines hold."""

from __future__ import annotations

__all__: list[str] = []


def _headerless_columns(lines: list[list[str]]) -> list[str] | None:
    """Return the column names for lines a profile with no heading row describes, or None.

    Every line must have the profile's number of columns, its fixed values, a date in its
    date format and an amount.
    """
    from datetime import datetime

    from ._load import _profiles

    def _fits(cells: list[str], date: int, amount: int, date_format: str) -> bool:
        try:
            datetime.strptime(cells[date], date_format)
            float(cells[amount].replace(",", ""))
        except ValueError:
            return False
        return True

    for profile in _profiles():
        if profile.fixed is None or not lines:
            continue
        header, mapping = profile.header, profile.mapping
        date, amount = header.index(mapping.date), header.index(mapping.amount or "")
        if all(
            len(cells) == len(header)
            and all(cells[index] == value for index, value in profile.fixed)
            and _fits(cells, date, amount, mapping.date_format or "")
            for cells in lines
        ):
            return list(header)
    return None
