"""Rows that run over several lines of a statement's table."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable

    from ._lines import _Line, _Phrase

__all__: list[str] = []


def _amounts(cells: list[str], text_at: int) -> int:
    """Count the cells holding an amount, leaving out the description."""
    from ._lines import _is_money

    return sum(_is_money(cell) for i, cell in enumerate(cells) if i != text_at)


def _join(row: list[str], cells: list[str]) -> None:
    """Add a line's cells to the row it belongs to."""
    row[:] = [f"{kept} {more}".strip() for kept, more in zip(row, cells, strict=True)]


def _is_wrap(cells: list[str], row: list[str], date_at: int, text_at: int) -> bool:
    """Whether a line close under a row carries on its cells, such as its type and description."""
    if cells[date_at] or _amounts(cells, text_at):
        return False
    return any(cells) and all(kept for kept, more in zip(row, cells, strict=True) if more)


def _starts_next(
    line: _Line,
    following: list[_Line],
    last_top: float,
    header: list[_Phrase],
    cells_of: Callable[[_Line, list[_Phrase]], list[str]],
    date_at: int,
    text_at: int,
) -> bool:
    """Whether a line of text sits clearly closer to a row starting below than to the row above."""
    from ._lines import _is_date

    step, top = line.top - last_top - 2, line.top
    for next_line in following:
        if next_line.top - top >= step:
            break
        cells = cells_of(next_line, header)
        if _is_date(cells[date_at]) or _amounts(cells, text_at):
            return True
        top = next_line.top
    return False
