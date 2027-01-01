"""Card statements whose headings take two lines."""

from __future__ import annotations

from pathlib import Path

from penzo.importers._pdf._read import _read_pdf

_SAMPLE = Path(__file__).parents[2] / "fixtures" / "importers" / "gb" / "hsbc" / "credit_4.pdf"


def test_headings_are_joined_and_card_marks_dropped() -> None:
    table = _read_pdf(_SAMPLE.read_bytes())

    assert table.columns == ["Received By Us", "Transaction Date", "Details", "Amount"]
    assert [cells[2] for _, cells in table.rows][:3] == [
        "EXAMPLE GROCERS",
        "SAMPLE RAIL APP",
        "Sample*Example Home Sampleton",
    ]
