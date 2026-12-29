"""Tidying rows that print the time beside the date, such as HDFC's card statements.

Their rupee sign is read as a letter of its own, a ``+`` before it marks money back to the card,
and a badge can sit between the date and the description.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ._lines import _Line, _Phrase

__all__: list[str] = []


def _timed_rows(lines: list[_Line]) -> list[_Line]:
    """Return a page's lines with each timed row's date, badge and amount made plain."""
    import re

    from ..._config import _IMPORTERS_FILE, _load_table

    settings = _load_table(_IMPORTERS_FILE, "pdf")
    timed = re.compile(r"^(\d{2}/\d{2}/\d{4})\s*\|\s*\d{2}:\d{2}$")
    tidied: list[_Line] = []
    for line in lines:
        found = timed.match(line.phrases[0].text) if line.phrases else None
        if found:
            first = line.phrases[0]._replace(text=found[1])
            rest = [
                phrase for phrase in line.phrases[1:] if phrase.text not in settings["timed_badges"]
            ]
            line = line._replace(phrases=[first, *_signed(rest, settings["rupee_glyph"])])
        tidied.append(line)
    return tidied


def _signed(phrases: list[_Phrase], glyph: str) -> list[_Phrase]:
    """Take the rupee glyph off an amount, keeping a ``+`` before it as a ``CR`` suffix."""
    from ._lines import _is_money

    signed: list[_Phrase] = []
    for phrase in phrases:
        mark = signed[-1].text if signed else ""
        if _is_money(phrase.text) and mark in (glyph, f"+ {glyph}"):
            signed.pop()
            if mark.startswith("+"):
                phrase = phrase._replace(text=f"{phrase.text} CR")
        signed.append(phrase)
    return signed
