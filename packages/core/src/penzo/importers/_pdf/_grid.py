"""Finding the transaction table in a statement's lines."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ._lines import _Line, _Phrase

__all__: list[str] = []


def _is_header(line: _Line) -> bool:
    """Whether the line names a date, a description and a money column."""
    from ..._config import _IMPORTERS_FILE, _load_table
    from .._detect import _plain

    headings = _load_table(_IMPORTERS_FILE, "headings")
    plain = {_plain(phrase.text) for phrase in line.phrases}
    money = [*headings["amount"], *headings["debit"], *headings["credit"], *headings["balance"]]
    return all(plain & set(names) for names in (headings["date"], headings["description"], money))


def _column_of(phrase: _Phrase, header: list[_Phrase]) -> int:
    from ._lines import _is_money

    if _is_money(phrase.text):
        # Amounts are mostly right aligned: the nearest heading, by its edges.
        return min(
            range(len(header)),
            key=lambda i: (
                max(0.0, phrase.x0 - header[i].x1, header[i].x0 - phrase.x1),
                abs(phrase.x1 - header[i].x1),
            ),
        )
    # Text is left aligned: the last column that starts before it.
    return max((i for i, head in enumerate(header) if head.x0 <= phrase.x0 + 2), default=0)


def _cells(line: _Line, header: list[_Phrase]) -> list[str]:
    cells: list[list[str]] = [[] for _ in header]
    for phrase in line.phrases:
        cells[_column_of(phrase, header)].append(phrase.text)
    return [" ".join(cell) for cell in cells]


def _under_headings(pages: list[list[_Line]]) -> tuple[list[str], list[list[str]]] | None:
    """Return the headings and rows of the table they head, or None when no line has them."""
    from .._detect import _plain
    from ._lines import _is_date, _is_money

    header: list[_Phrase] = []
    names: list[str] = []
    date_at = text_at = 0
    rows: list[list[str]] = []
    for lines in pages:
        headed = [i for i, line in enumerate(lines) if _is_header(line)]
        # Lines above a page's headings are its letterhead.
        if headed:
            lines = lines[headed[0] :]
        last_top: float | None = None
        # A description's first line can sit just above the line with its date and amount.
        above: tuple[float, str] | None = None
        for line in lines:
            if _is_header(line):
                plain = [_plain(phrase.text) for phrase in line.phrases]
                if not header:
                    names = [phrase.text for phrase in line.phrases]
                    date_at = next(i for i, name in enumerate(plain) if "date" in name)
                    text_at = _description_at(plain)
                if len(line.phrases) == len(names):
                    header = line.phrases
                last_top = None
                continue
            if not header:
                continue
            cells = _cells(line, header)
            near = last_top is not None and line.top - last_top <= line.height * 2.5
            dated = _is_date(cells[date_at])
            money = any(_is_money(cell) for i, cell in enumerate(cells) if i != text_at)
            if dated or (money and near):
                if above and line.top - above[0] <= line.height * 1.5:
                    cells[text_at] = f"{above[1]} {cells[text_at]}".strip()
                rows.append(cells)
                last_top = line.top
            elif near and cells[text_at] and sum(map(bool, cells)) == 1:
                rows[-1][text_at] = f"{rows[-1][text_at]} {cells[text_at]}".strip()
                last_top = line.top
            alone = not near and cells[text_at] and sum(map(bool, cells)) == 1
            above = (line.top, cells[text_at]) if alone else None
    return (names, rows) if header else None


def _description_at(plain: list[str]) -> int:
    from ..._config import _IMPORTERS_FILE, _load_table

    wanted = _load_table(_IMPORTERS_FILE, "headings")["description"]
    return next(plain.index(name) for name in wanted if name in plain)
