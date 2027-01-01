"""Statements with a side panel beside the table, and dates written without a year."""

from __future__ import annotations

from dataclasses import replace

from penzo.importers._pdf._grid import _under_headings
from penzo.importers._pdf._lines import _Line, _Phrase
from penzo.importers._reading._detect import _detect
from penzo.importers._rows._normalise import _complete, _rows
from penzo.importers._shared import _Table


def _line(top: float, *cells: tuple[str, float, float]) -> _Line:
    return _Line(top, 9, [_Phrase(*cell) for cell in cells])


def test_a_side_panel_level_with_the_headings_is_left_out() -> None:
    header = _line(
        0,
        ("Date", 40, 58),
        ("Description", 95, 140),
        ("Amount", 250, 280),
        ("Balance", 330, 362),
        ("End balance", 405, 450),
        ("£90.00", 490, 520),
    )
    row = _line(
        20,
        ("1-Apr", 40, 60),
        ("EXAMPLE SHOP", 95, 170),
        ("-£10.00", 250, 280),
        ("£90.00", 332, 362),
        ("Average credit", 405, 460),
    )
    beside = _line(30, ("£1,000.00", 490, 525))

    table = _under_headings([[header, row, beside]])

    assert table == (
        ["Date", "Description", "Amount", "Balance"],
        [["1-Apr", "EXAMPLE SHOP", "-£10.00", "£90.00"]],
    )


def test_a_date_given_its_year_reads_with_another_date_format() -> None:
    table = _Table(["Date", "Description", "Amount"], [(1, ["2020-04-01", "SHOP", "-10.00"])])
    mapping = _detect(table.columns)
    assert mapping is not None
    mapping = _complete(replace(mapping, date_format="%d %b %Y"), table, month_first=False)

    [row] = _rows(table, mapping, "GBP")

    assert row.date is not None
    assert row.date.isoformat() == "2020-04-01"
