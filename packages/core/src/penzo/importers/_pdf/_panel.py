"""Leaving out a side panel printed level with a statement's table."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ._lines import _Line

__all__: list[str] = []


def _without_panel(lines: list[_Line]) -> list[_Line]:
    """Return the lines from a table's headings down, without any side panel beside the table.

    A column heading is never an amount, so an amount on the heading line belongs to a panel.
    The table ends after the last money heading before it, and words nearer the panel than the
    table are left out.
    """
    from ..._config import _IMPORTERS_FILE, _load_table
    from .._reading._detect import _plain
    from ._lines import _is_money

    phrases = lines[0].phrases
    if not any(_is_money(phrase.text) for phrase in phrases):
        return lines
    headings = _load_table(_IMPORTERS_FILE, "headings")
    money = {name for kind in ("amount", "debit", "credit", "balance") for name in headings[kind]}
    last = max(
        (i for i, phrase in enumerate(phrases) if _plain(phrase.text) in money), default=None
    )
    if last is None or last + 1 == len(phrases):
        return lines
    edge = (phrases[last].x1 + phrases[last + 1].x0) / 2
    kept = (
        line._replace(phrases=[phrase for phrase in line.phrases if phrase.x0 < edge])
        for line in lines
    )
    return [line for line in kept if line.phrases]
