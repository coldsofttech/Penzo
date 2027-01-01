"""Reading statements that mark each entry with a payment type code, such as HSBC's.

An entry may run over several lines, with its amount on the last one, and only the first entry
of a day is dated. The code itself is left out of the description, and so are the lines that
only carry a balance over.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ._lines import _Line, _Phrase

__all__: list[str] = []

# "DD", "VIS", "OBP" and the contactless mark.
_CODE = re.compile(r"^(?:[A-Z]{2,4}|\){3})$")


def _by_type_code(pages: list[list[_Line]]) -> tuple[list[str], list[list[str]]] | None:
    """Return the headings and rows, or None when the statement is not laid out this way."""
    from ..._config import _IMPORTERS_FILE, _load_table
    from .._reading._detect import _plain
    from ._grid import _cells, _description_at, _is_header
    from ._lines import _is_date, _is_money

    wanted = _load_table(_IMPORTERS_FILE, "pdf")["type_code_headings"]
    carried = _load_table(_IMPORTERS_FILE, "rows")["not_transactions"]
    balances = _load_table(_IMPORTERS_FILE, "headings")["balance"]
    header: list[_Phrase] = []
    names: list[str] = []
    date_at = text_at = 0
    balance_at: set[int] = set()
    date = ""
    coded = False
    rows: list[list[str]] = []
    for lines in pages:
        headed = [i for i, line in enumerate(lines) if _is_header(line)]
        entry: list[str] | None = None
        last_top = 0.0
        for line in lines[headed[0] :] if headed else lines:
            if _is_header(line):
                if not header:
                    names = [phrase.text for phrase in line.phrases]
                    plain = [_plain(name) for name in names]
                    text_at = _description_at(plain)
                    if plain[text_at] not in wanted:
                        return None
                    date_at = next(i for i, name in enumerate(plain) if "date" in name)
                    balance_at = {i for i, name in enumerate(plain) if name in balances}
                if len(line.phrases) == len(names):
                    header = line.phrases
                continue
            if not header:
                continue
            # The date and the code sit to the left of where the details start.
            edge = header[text_at].x0 - 2
            left = [phrase.text for phrase in line.phrases if phrase.x0 < edge]
            dated = next((text for text in left if _is_date(text)), "")
            code = any(_CODE.match(text) for text in left)
            cells = _cells(
                line._replace(phrases=[each for each in line.phrases if each.x0 >= edge]), header
            )
            date = dated or date
            coded = coded or code
            if dated or code:
                entry = cells
                entry[date_at] = date
            elif entry and line.top - last_top <= line.height * 2.5:
                entry = [f"{old} {new}".strip() for old, new in zip(entry, cells, strict=True)]
            else:
                entry = None
            last_top = line.top
            if not entry:
                continue
            money = {i for i, cell in enumerate(entry) if i != text_at and _is_money(cell)}
            if money:
                description = entry[text_at].casefold()
                if money - balance_at or not any(words in description for words in carried):
                    rows.append(entry)
                entry = None
    return (names, rows) if coded else None
