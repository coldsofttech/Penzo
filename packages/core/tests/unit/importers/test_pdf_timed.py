"""Card statements that print the time beside each date, such as HDFC's."""

from __future__ import annotations

from pathlib import Path

from penzo.importers._pdf._read import _read_pdf

_SAMPLE = Path(__file__).parents[2] / "fixtures" / "importers" / "in" / "hdfc" / "credit_4.pdf"


def test_time_badge_and_rupee_sign_are_taken_off() -> None:
    table = _read_pdf(_SAMPLE.read_bytes())

    assert [cells[:4] for _, cells in table.rows][:3] == [
        ["20/11/2025", "SAMPLE*EXAMPLEAPP", "", "2.00"],
        ["24/11/2025", "EXAMPLE BARBECUE SAMPLETON", "+ 66", "5,035.00"],
        ["24/11/2025", "SAMPLE*EXAMPLEAPP", "", "2.00 CR"],
    ]
