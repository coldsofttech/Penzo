"""Recognise a merchant by the words a family added to it, or by the name of its own."""

from __future__ import annotations

from typing import Any

__all__: list[str] = []


def _family_matcher(rows: list[Any]) -> Any:
    """Return a function finding the family's merchant in a description, or None.

    The longest word or name found is the most exact, and so wins.
    """
    from ._clean import _pattern

    words = [(_pattern({"match": row.keywords}), row) for row in rows if row.keywords]
    # Shipped merchants match by their words, not their name; the family may have edited one.
    names = [(row.name.casefold(), row) for row in rows if not row.system]

    def find(description: str) -> Any:
        folded = description.casefold()
        found = [(len(name), row) for name, row in names if name in folded]
        for pattern, row in words:
            found += [(len(hit), row) for hit in pattern.findall(description)]
        return max(found, key=lambda each: each[0])[1] if found else None

    return find
