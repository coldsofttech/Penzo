"""Statements that start each entry with a payment type code."""

from __future__ import annotations

from pathlib import Path

from penzo.importers._pdf._read import _read_pdf

_SAMPLE = Path(__file__).parents[2] / "fixtures" / "importers" / "gb" / "hsbc" / "current_4.pdf"


def test_entries_keep_their_day_and_drop_the_type_code() -> None:
    rows = [cells for _, cells in _read_pdf(_SAMPLE.read_bytes()).rows]

    assert [cells[:2] for cells in rows[:3]] == [
        ["30 Oct 26", "EXAMPLE EMPLOYER"],
        ["01 Nov 26", "EXAMPLE CARD SERVICES 000000******0000"],
        ["01 Nov 26", "Alex Example PP0000000000"],
    ]
    assert not any("BALANCE" in cells[1] for cells in rows)
    assert rows[-2][:3] == ["19 Nov 26", "INTL 0000000000 EXAMPLE.COM/BILL SAMPLETON", "3.00"]
