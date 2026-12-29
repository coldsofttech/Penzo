"""Finding the transaction table in a statement's lines."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ._lines import _Line, _Phrase

__all__: list[str] = []


def _is_header(line: _Line) -> bool:
    """Whether the line names a date, a description and a money column."""
    from ..._config import _IMPORTERS_FILE, _load_table
    from .._reading._detect import _plain

    headings = _load_table(_IMPORTERS_FILE, "headings")
    plain = {_plain(phrase.text) for phrase in line.phrases}
    money = [*headings["amount"], *headings["debit"], *headings["credit"], *headings["balance"]]
    return all(plain & set(names) for names in (headings["date"], headings["description"], money))


def _column_of(phrase: _Phrase, header: list[_Phrase]) -> int:
    from ._lines import _is_date, _is_money

    if _is_date(phrase.text) and (dated := _date_column_of(phrase, header)) is not None:
        return dated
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


def _date_column_of(phrase: _Phrase, header: list[_Phrase]) -> int | None:
    """Return the date column a date lies most under: it may start left of its heading."""
    from .._reading._detect import _plain

    overlaps = {
        i: min(phrase.x1, head.x1) - max(phrase.x0, head.x0)
        for i, head in enumerate(header)
        if "date" in _plain(head.text)
    }
    best = max(overlaps, key=overlaps.__getitem__, default=None)
    return best if best is not None and overlaps[best] > 0 else None


def _cells(line: _Line, header: list[_Phrase]) -> list[str]:
    cells: list[list[str]] = [[] for _ in header]
    for phrase in line.phrases:
        cells[_column_of(phrase, header)].append(phrase.text)
    return [" ".join(cell) for cell in cells]


def _under_headings(pages: list[list[_Line]]) -> tuple[list[str], list[list[str]]] | None:
    """Return the headings and rows of the table they head, or None when no line has them."""
    from .._reading._detect import _plain
    from ._lines import _is_date
    from ._panel import _without_panel
    from ._wrapped import _amounts, _is_wrap, _join, _starts_next

    header: list[_Phrase] = []
    names: list[str] = []
    date_at = text_at = 0
    rows: list[list[str]] = []
    for lines in pages:
        headed = [i for i, line in enumerate(lines) if _is_header(line)]
        # Lines above a page's headings are its letterhead.
        if headed:
            lines = _without_panel(lines[headed[0] :])
        last_top: float | None = None
        after = None if headed or not rows else _after_letterhead(lines)
        if after:
            # The last row of the page before may run on to this one.
            lines, last_top = after, after[0].top
        # A description's first lines can sit just above the line with its date and amount.
        above: tuple[float, str] | None = None
        for i, line in enumerate(lines):
            if _is_header(line):
                plain = [_plain(phrase.text) for phrase in line.phrases]
                if not header:
                    names = [phrase.text for phrase in line.phrases]
                    date_at = next(i for i, name in enumerate(plain) if "date" in name)
                    text_at = _description_at(plain)
                if len(line.phrases) == len(names):
                    header = _widened(line.phrases, date_at, text_at)
                last_top = None
                continue
            if not header:
                continue
            cells = _cells(line, header)
            close = last_top is not None and line.top - last_top <= line.height * 2.5
            headed_by = above and line.top - above[0] <= line.height * 1.5
            dated = _is_date(cells[date_at])
            money = _amounts(cells, text_at)
            # An amount with a running balance is a transaction however far down it is.
            full = bool(rows and cells[text_at]) and money > 1
            if dated or (
                money and (close or headed_by or full) and not _is_summary(cells[text_at])
            ):
                if above and headed_by:
                    cells[text_at] = f"{above[1]} {cells[text_at]}".strip()
                # An amount may sit on the last line of the row it belongs to.
                if close and not (dated or headed_by or _amounts(rows[-1], text_at)):
                    _join(rows[-1], cells)
                else:
                    rows.append(cells)
                last_top, above = line.top, None
                continue
            alone = bool(cells[text_at]) and sum(map(bool, cells)) == 1
            wraps = close and _is_wrap(cells, rows[-1], date_at, text_at)
            if last_top is not None and (wraps or (alone and close)):
                following = lines[i + 1 : i + 4]
                if not _starts_next(line, following, last_top, header, _cells, date_at, text_at):
                    _join(rows[-1], cells)
                    last_top, above = line.top, None
                    continue
            if alone:
                joined = f"{above[1]} {cells[text_at]}" if above and headed_by else cells[text_at]
                above = (line.top, joined)
            else:
                above = None
    return (names, rows) if header else None


def _is_summary(text: str) -> bool:
    """Whether the text names a total or balance line, which is not a transaction."""
    from ..._config import _IMPORTERS_FILE, _load_table
    from .._reading._detect import _plain

    return _plain(text) in _load_table(_IMPORTERS_FILE, "rows")["not_transactions"]


def _widened(header: list[_Phrase], date_at: int, text_at: int) -> list[_Phrase]:
    """Start the description where the heading before it ends, as its own may be centred."""
    if text_at <= date_at:
        return header
    widened = list(header)
    start = min(header[text_at].x0, header[text_at - 1].x1)
    widened[text_at] = header[text_at]._replace(x0=start)
    return widened


def _after_letterhead(lines: list[_Line]) -> list[_Line] | None:
    """Return the lines under a letterhead's last line, or None when the page has no such line."""
    from ..._config import _IMPORTERS_FILE, _load_table
    from .._reading._detect import _plain

    ends = _load_table(_IMPORTERS_FILE, "pdf")["letterhead_ends"]
    for i, line in enumerate(lines):
        if any(_plain(phrase.text) in ends for phrase in line.phrases):
            return lines[i + 1 :]
    return None


def _description_at(plain: list[str]) -> int:
    from ..._config import _IMPORTERS_FILE, _load_table

    wanted = _load_table(_IMPORTERS_FILE, "headings")["description"]
    return next(plain.index(name) for name in wanted if name in plain)
