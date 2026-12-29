"""Statements whose description heading is centred, and whose rows run over pages."""

from __future__ import annotations

from pathlib import Path

from penzo.importers._pdf._grid import _under_headings
from penzo.importers._pdf._lines import _Line, _Phrase
from penzo.importers._pdf._read import _read_pdf

_SAMPLE = Path(__file__).parents[2] / "fixtures" / "importers" / "in" / "hdfc" / "savings_4.pdf"


def test_descriptions_are_whole_and_apart_from_the_date() -> None:
    table = _read_pdf(_SAMPLE.read_bytes())

    assert [cells[:2] for _, cells in table.rows][::3] == [
        ["01/09/26", "UPI-AUTOPAY-EXAMPLE SAMPLEGOLD@EXAMPLE OLD WILL BE PURCH"],
        ["04/09/26", "UPI-AUTOPAY-EXAMPLE SAMPLEGOLD@EXAMPLE OLD WILL BE PURCH"],
    ]


def test_narration_above_a_dated_line_belongs_to_it_and_totals_are_left_out() -> None:
    table = _read_pdf((_SAMPLE.parents[1] / "axis" / "savings_4.pdf").read_bytes())

    assert len(table.rows) == 6
    assert [cells[2] for _, cells in table.rows][:2] == [
        "UPI/P2A/000000000001/SAMPLE /Paymen/EXAMPLE BANK",
        "UPI/P2M/000000000002/EXAMPLE CAFE /Paymen/SAMPLE BANK",
    ]


def test_dates_left_of_their_heading_stay_in_their_own_columns() -> None:
    def line(top: float, *cells: tuple[str, float, float]) -> _Line:
        return _Line(top, 9, [_Phrase(*cell) for cell in cells])

    header = line(
        0,
        ("Transaction Date", 34, 108),
        ("Value Date", 133, 179),
        ("Description", 237, 287),
        ("Amount", 352, 385),
    )
    row = line(
        20,
        ("June04, 2026", 45, 100),
        ("June04, 2026", 130, 185),
        ("EXAMPLE", 201, 260),
        ("INR347.00", 348, 391),
    )

    table = _under_headings([[header, row]])

    assert table is not None
    assert table[1] == [["June04, 2026", "June04, 2026", "EXAMPLE", "INR347.00"]]
