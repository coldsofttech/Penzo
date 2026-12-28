"""A table for a statement with no heading row Penzo knows, so its columns can be chosen."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ._lines import _Line

__all__: list[str] = []


def _without_headings(pages: list[list[_Line]]) -> tuple[list[str], list[list[str]]]:
    """Take each line that starts with a date and holds an amount. Amounts that end at the
    same place on the page share a column.
    """
    from ._lines import _is_date, _is_money

    found = [
        line
        for lines in pages
        for line in lines
        if len(line.phrases) > 1
        and _is_date(line.phrases[0].text)
        and any(_is_money(phrase.text) for phrase in line.phrases[1:])
    ]
    edges: list[float] = []
    for x1 in sorted(p.x1 for line in found for p in line.phrases[1:] if _is_money(p.text)):
        if not edges or x1 - edges[-1] > 8:
            edges.append(x1)
        else:
            edges[-1] = x1
    money = ["Amount"] if len(edges) == 1 else [f"Money {i + 1}" for i in range(len(edges))]
    rows = []
    for line in found:
        amounts = [""] * len(edges)
        words = []
        for phrase in line.phrases[1:]:
            if _is_money(phrase.text):
                nearest = min(range(len(edges)), key=lambda i: abs(edges[i] - phrase.x1))
                amounts[nearest] = phrase.text
            else:
                words.append(phrase.text)
        rows.append([line.phrases[0].text, " ".join(words), *amounts])
    return ["Date", "Description", *money], rows
