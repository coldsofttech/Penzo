"""Rows whose description runs over several lines of a statement."""

from __future__ import annotations

from penzo.importers._pdf._grid import _under_headings
from penzo.importers._pdf._lines import _is_money, _Line, _Phrase


def _line(top: float, *cells: tuple[str, float, float]) -> _Line:
    return _Line(top, 7, [_Phrase(*cell) for cell in cells])


def test_a_bracket_closing_a_remark_is_not_an_amount() -> None:
    assert not _is_money("£1.00)")
    assert _is_money("(£1.00)")


def test_two_lines_above_a_dated_line_belong_to_it() -> None:
    header = _line(0, ("Date", 40, 58), ("Description", 200, 250), ("Amount", 450, 480))
    table = _under_headings(
        [
            [
                header,
                _line(20, ("01 Nov 2023", 40, 90), ("FIRST", 200, 240), ("-1.00", 455, 480)),
                _line(37, ("SECOND", 200, 240)),
                _line(45, ("ROW", 200, 220)),
                _line(49, ("02 Nov 2023", 40, 90), ("-2.00", 455, 480)),
            ]
        ]
    )

    assert table is not None
    assert [cells[1] for cells in table[1]] == ["FIRST", "SECOND ROW"]
