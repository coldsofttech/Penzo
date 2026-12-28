"""The headings and rows read from a statement, whatever its file type."""

from __future__ import annotations

from typing import NamedTuple

__all__: list[str] = []


class _Table(NamedTuple):
    columns: list[str]
    rows: list[tuple[int, list[str]]]
