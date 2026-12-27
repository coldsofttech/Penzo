"""Reading a CSV file into headings and rows, whatever its encoding and delimiter."""

from __future__ import annotations

from typing import Any, NamedTuple

__all__: list[str] = []


class _Table(NamedTuple):
    columns: list[str]
    rows: list[tuple[int, list[str]]]


def _settings() -> dict[str, Any]:
    """Return the limits and delimiters for reading a CSV file."""
    from .._config import _IMPORTERS_FILE, _load_table

    return _load_table(_IMPORTERS_FILE, "csv")


def _decode(data: bytes) -> str:
    from ._errors import StatementError

    max_bytes = _settings()["max_bytes"]
    if len(data) > max_bytes:
        raise StatementError(f"The file is larger than {max_bytes // (1024 * 1024)} MB.")
    encodings: tuple[str, ...]
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        encodings = ("utf-16",)
    elif b"\x00" in data:
        raise StatementError("This is not a CSV file.")
    else:
        encodings = ("utf-8-sig", "cp1252")
    for encoding in encodings:
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise StatementError("The file's text encoding is not supported.")


def _delimiter(text: str) -> str:
    """Return the delimiter that appears on the most of the first lines."""
    settings = _settings()
    lines = text.splitlines()[: settings["header_search"]]
    delimiters: str = settings["delimiters"]
    return max(delimiters, key=lambda mark: sum(mark in line for line in lines))


def _read(data: bytes) -> _Table:
    """Split a file into headings and rows, skipping any preamble above the headings.

    A file with no heading row is given the columns of the profile that describes it.

    Raises:
        StatementError: If the file is too large, is not text or has no rows.
    """
    import csv
    import io

    from ._errors import StatementError
    from ._profiles._headerless import _headerless_columns

    settings = _settings()
    max_rows, header_search = settings["max_rows"], settings["header_search"]
    text = _decode(data)
    reader = csv.reader(io.StringIO(text, newline=""), delimiter=_delimiter(text))
    lines: list[tuple[int, list[str]]] = []
    try:
        for cells in reader:
            stripped = [cell.strip() for cell in cells]
            if any(stripped):
                lines.append((reader.line_num, stripped))
            if len(lines) > max_rows + header_search:
                raise StatementError(f"The file has more than {max_rows} rows.")
    except csv.Error:
        raise StatementError("The file is not a valid CSV file.") from None
    if not lines:
        raise StatementError("The file is empty.")
    named = _headerless_columns([cells for _, cells in lines[:header_search]])
    if named is not None:
        if len(lines) > max_rows:
            raise StatementError(f"The file has more than {max_rows} rows.")
        return _Table(named, lines)
    # The headings are the first of the widest lines near the top.
    top = lines[:header_search]
    widest = max(sum(map(bool, cells)) for _, cells in top)
    start = next(i for i, (_, cells) in enumerate(top) if sum(map(bool, cells)) == widest)
    columns = [name or f"Column {i + 1}" for i, name in enumerate(lines[start][1])]
    columns = [
        name if name not in columns[:i] else f"{name} ({i + 1})" for i, name in enumerate(columns)
    ]
    rows = lines[start + 1 :]
    if widest < 2 or not rows:
        raise StatementError("No rows were found in the file.")
    if len(rows) > max_rows:
        raise StatementError(f"The file has more than {max_rows} rows.")
    return _Table(columns, rows)
