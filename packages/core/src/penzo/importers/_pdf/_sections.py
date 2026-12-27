"""Splitting a statement that covers several accounts, such as one with savings pots."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ._lines import _Line

__all__: list[str] = []


def _title(lines: list[_Line], titles: list[dict[str, str]]) -> str | None:
    """Return the name of the section a page starts, or None when it starts none."""
    texts = [[phrase.text.casefold() for phrase in line.phrases] for line in lines]
    for known in titles:
        if not any(known["title"].casefold() in line for line in texts):
            continue
        under = known.get("named_by", "").casefold()
        # The name is printed on the line above its label.
        for at, line in enumerate(texts):
            if under and at and under in line:
                return f"{known['label']}: {lines[at - 1].phrases[-1].text}"
        return known["label"]
    return None


def _sections(pages: list[list[_Line]]) -> dict[str, list[list[_Line]]]:
    """Group pages by the section they belong to. A page with no title continues the one
    before; a file with no titles is a single unnamed section.
    """
    from ..._config import _IMPORTERS_FILE, _load_table

    titles = _load_table(_IMPORTERS_FILE, "pdf")["sections"]
    found: dict[str, list[list[_Line]]] = {}
    name = ""
    for lines in pages:
        name = _title(lines, titles) or name
        found.setdefault(name, []).append(lines)
    return found
