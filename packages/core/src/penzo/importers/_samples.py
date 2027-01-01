"""What an add-on needs to make a sample of a statement: its layout and how it reads."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ._shared import _Table

__all__: list[str] = []


def statement_layout(
    data: bytes, password: str | None = None
) -> list[tuple[float, float, list[dict[str, Any]]]]:
    """Return the width, height and positioned words of each page of a PDF statement.

    Raises:
        PasswordRequiredError: If the file is locked and the password does not open it.
        StatementError: If the file is too large, damaged or a scanned image.
    """
    from ._pdf._open import _pages

    sizes: list[tuple[float, float]] = []
    pages = _pages(data, password, sizes=sizes)
    return [(width, height, words) for (width, height), words in zip(sizes, pages, strict=True)]


def statement_cells(data: bytes) -> tuple[str, list[list[str]]]:
    """Return the delimiter of a CSV statement and every line's cells, as written.

    Raises:
        StatementError: If the file is not a CSV file, or is too large.
    """
    import csv
    import io

    from ._csv._text import _decode, _delimiter
    from ._errors import StatementError
    from ._shared import _settings

    text = _decode(data)
    delimiter = _delimiter(text)
    limits = _settings()
    most = limits["max_rows"] + limits["header_search"]
    lines: list[list[str]] = []
    try:
        for cells in csv.reader(io.StringIO(text, newline=""), delimiter=delimiter):
            lines.append(cells)
            if len(lines) > most:
                raise StatementError(f"The file has more than {limits['max_rows']} rows.")
    except csv.Error:
        raise StatementError("The file is not a valid CSV file.") from None
    return delimiter, lines


def statement_tables(
    data: bytes, password: str | None = None, *, month_first: bool = False
) -> list[tuple[list[str], list[tuple[int, list[str]]]]]:
    """Return the columns and rows Penzo reads, one table for each account in the file.

    Raises:
        PasswordRequiredError: If the file is locked and the password does not open it.
        StatementError: If no statement can be read from it.
    """
    from ._errors import SectionRequiredError
    from ._pdf._open import _is_pdf

    if not _is_pdf(data):
        from ._csv._reader import _read

        return [_plain(_read(data))]
    from ._pdf._read import _read_pdf

    try:
        return [_plain(_read_pdf(data, password, month_first=month_first))]
    except SectionRequiredError as exc:
        return [
            _plain(_read_pdf(data, password, section=name, month_first=month_first))
            for name in exc.sections
        ]


def _plain(table: _Table) -> tuple[list[str], list[tuple[int, list[str]]]]:
    columns, rows = table
    return columns, rows


def statement_words() -> frozenset[str]:
    """Return every word, lower case, that bank profiles and the importer settings look for."""
    import re
    from pathlib import Path

    from .._config import _IMPORTERS_FILE
    from .._config._sources import _read_file, _toml_files

    profiles = Path(__file__).parent / "_profiles" / "data"
    settings = Path(__file__).parents[1] / "_config" / _IMPORTERS_FILE
    words: set[str] = set()
    for path in (*_toml_files(profiles), settings):
        text = (_read_file(path) or b"").decode("utf-8")
        for quoted in re.findall(r'"([^"\n]*)"', text):
            words.update(word.lower() for word in re.findall(r"[A-Za-z]{2,}", quoted))
    return frozenset(words)


def support_email() -> str:
    """Return the address to send a statement sample to."""
    from .._config import _LICENSING_FILE, _load_table

    return str(_load_table(_LICENSING_FILE, "contact")["email"])
