"""Working out which column is which from the headings."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .._model import ColumnMapping

__all__: list[str] = []


def _plain(heading: str) -> str:
    import re

    without_brackets = re.sub(r"\(.*?\)", " ", heading.casefold())
    return " ".join(re.sub(r"[^a-z]+", " ", without_brackets).split())


def _detect(columns: list[str]) -> ColumnMapping | None:
    """Return a mapping when the date, description and money columns are all recognised."""
    from ..._config import _IMPORTERS_FILE, _load_table
    from .._model import ColumnMapping

    plain = {_plain(name): name for name in reversed(columns)}
    found: dict[str, Any] = {
        field: next((plain[heading] for heading in headings if heading in plain), None)
        for field, headings in _load_table(_IMPORTERS_FILE, "headings").items()
    }
    date, description = found.pop("date"), found.pop("description")
    split = found["debit"] is not None and found["credit"] is not None
    if date is None or description is None or not (split or found["amount"]):
        return None
    if split:
        found["amount"] = None
    else:
        found["debit"] = found["credit"] = None
    return ColumnMapping(date=date, description=description, **found)
