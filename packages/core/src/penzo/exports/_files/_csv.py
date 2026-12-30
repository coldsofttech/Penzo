"""CSV that a spreadsheet opens without running anything in it."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

__all__: list[str] = []

# A cell starting with one of these is read as a formula by spreadsheets.
_FORMULA = ("=", "+", "-", "@", "\t", "\r")


def safe_cell(value: Any) -> Any:
    """Return a value as a spreadsheet may safely hold it: text is never a formula."""
    if isinstance(value, str) and value.startswith(_FORMULA):
        return f"'{value}"
    return value


def to_csv(headers: Sequence[str], rows: Iterable[Sequence[Any]]) -> bytes:
    """Return a header line and rows as UTF-8 CSV, marked so that Excel reads it as such."""
    import csv
    import io

    text = io.StringIO()
    writer = csv.writer(text)
    writer.writerow([safe_cell(each) for each in headers])
    writer.writerows([safe_cell(each) for each in row] for row in rows)
    return text.getvalue().encode("utf-8-sig")
