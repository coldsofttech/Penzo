"""Find where a value, or a pattern such as YBLUPI-<numbers>-G, is printed on a page."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pymupdf

_NUMBERS = "<numbers>"


def find(page: pymupdf.Page, value: str) -> list[list[pymupdf.Rect]]:
    """Return one list of boxes per match; a match wrapped over two lines has two boxes."""
    if _NUMBERS not in value.lower():
        return [[box] for box in page.search_for(value)]
    return _find_pattern(page, value)


def _find_pattern(page: pymupdf.Page, value: str) -> list[list[pymupdf.Rect]]:
    import pymupdf

    # Spaces and line breaks are ignored on both sides, so a wrapped reference still matches.
    literals = re.split(_NUMBERS, "".join(value.split()), flags=re.IGNORECASE)
    pattern = re.compile(r"\d+".join(map(re.escape, literals)), re.IGNORECASE)

    text: list[str] = []
    places: list[tuple[int, pymupdf.Rect]] = []
    line_number = 0
    for block in page.get_text("rawdict", flags=pymupdf.TEXTFLAGS_SEARCH)["blocks"]:
        for line in block.get("lines", []):
            line_number += 1
            for span in line["spans"]:
                for char in span["chars"]:
                    if not char["c"].isspace():
                        text.append(char["c"])
                        places.append((line_number, pymupdf.Rect(char["bbox"])))

    matches = []
    for match in pattern.finditer("".join(text)):
        boxes: dict[int, pymupdf.Rect] = {}
        for number, box in places[match.start() : match.end()]:
            boxes[number] = boxes[number] | box if number in boxes else box
        matches.append(list(boxes.values()))
    return matches
