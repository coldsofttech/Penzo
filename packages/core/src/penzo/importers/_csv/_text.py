"""Turning a CSV file's bytes into text, and finding its delimiter."""

from __future__ import annotations

from .._shared import _settings

__all__: list[str] = []


def _decode(data: bytes) -> str:
    from .._errors import StatementError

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
