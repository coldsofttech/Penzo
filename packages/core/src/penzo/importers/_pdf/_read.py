"""Turning a PDF statement into headings and rows."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable

    from .._shared import _Table

__all__: list[str] = []


def _read_pdf(
    data: bytes,
    password: str | None = None,
    *,
    section: str | None = None,
    month_first: bool = False,
    year: int | None = None,
    progress: Callable[[int, int], None] | None = None,
    cancelled: Callable[[], bool] | None = None,
) -> _Table:
    """Split a PDF statement into headings and rows.

    Raises:
        PasswordRequiredError: If the file is locked and the password does not open it.
        SectionRequiredError: If several sections have rows and ``section`` names none of them.
        ImportCancelledError: If cancelled.
        YearRequiredError: If dates have no year and neither the file nor ``year`` gives one.
        StatementError: If the file cannot be read or has no transactions.
    """
    from .._errors import StatementError
    from .._shared import _settings, _Table
    from ._card import _card_rows, _joined_headings
    from ._choose import _chosen
    from ._grid import _under_headings
    from ._lines import _lines
    from ._loose import _without_headings
    from ._open import _pages
    from ._sections import _sections
    from ._stacked import _by_type_code
    from ._timed import _timed_rows
    from ._years import _add_years

    pages = [
        _timed_rows(_joined_headings(_lines(words)))
        for words in _pages(data, password, progress=progress, cancelled=cancelled)
    ]
    tables = {
        name: _by_type_code(part) or _under_headings(part) or _without_headings(part)
        for name, part in _sections(pages).items()
    }
    columns, rows = _chosen(tables, section)
    max_rows = _settings()["max_rows"]
    if not rows:
        raise StatementError("No transactions were found in the file.")
    if len(rows) > max_rows:
        raise StatementError(f"The file has more than {max_rows} rows.")
    columns = [
        name if name not in columns[:i] else f"{name} ({i + 1})" for i, name in enumerate(columns)
    ]
    text = "\n".join(
        " ".join(phrase.text for phrase in line.phrases) for lines in pages for line in lines
    )
    rows = _card_rows(columns, rows)
    _add_years(columns, rows, text, month_first, year)
    return _Table(columns, list(enumerate(rows, start=1)))


def _pdf_text(data: bytes) -> str:
    """Return the words of a PDF that needs no password."""
    from ._open import _pages

    return "\n".join(" ".join(word["text"] for word in page) for page in _pages(data))
