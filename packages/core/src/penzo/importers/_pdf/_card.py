"""Reading card statements whose headings take two lines, such as HSBC's.

"Amount" sits on a line of its own above the other headings, a description may start with a mark for
how the card was used, and pages after the first of the table may not repeat the headings.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ._lines import _Line

__all__: list[str] = []


def _joined_headings(lines: list[_Line]) -> list[_Line]:
    """Return a page's lines with a money heading moved down into the headings below it."""
    from ..._config import _IMPORTERS_FILE, _load_table
    from .._reading._detect import _plain
    from ._grid import _is_header

    headings = _load_table(_IMPORTERS_FILE, "headings")
    money = {*headings["amount"], *headings["debit"], *headings["credit"]}
    joined: list[_Line] = []
    for line in lines:
        above = joined[-1] if joined else None
        if (
            above is not None
            and len(above.phrases) == 1
            and _plain(above.phrases[0].text) in money
            and line.top - above.top <= line.height * 1.5
            and not _is_header(line)
        ):
            phrases = sorted([*line.phrases, *above.phrases], key=lambda each: each.x0)
            merged = line._replace(phrases=phrases)
            if _is_header(merged):
                joined[-1] = merged
                continue
        joined.append(line)
    return joined


def _card_rows(columns: list[str], rows: list[list[str]]) -> list[list[str]]:
    """Tidy the rows of a statement of this kind, and return any other statement's as they are.

    Only lines with a transaction date and an amount are transactions: later pages have no
    headings, so their letterhead and instalment tables would otherwise be read too. Card marks
    are taken off the start of descriptions.
    """
    from ..._config import _IMPORTERS_FILE, _load_table
    from .._reading._detect import _plain
    from ._grid import _description_at
    from ._lines import _is_date, _is_money

    settings = _load_table(_IMPORTERS_FILE, "pdf")
    plain = [_plain(name) for name in columns]
    if settings["card_statement_heading"] not in plain:
        return rows
    at = _description_at(plain)
    date_at = next(i for i, name in enumerate(plain) if "date" in name)
    money_at = plain.index("amount")
    found = [row for row in rows if _is_date(row[date_at]) and _is_money(row[money_at])]
    for row in found:
        first, _, rest = row[at].partition(" ")
        if first in settings["card_marks"] and rest:
            row[at] = rest
    return found
