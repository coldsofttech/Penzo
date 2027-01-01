"""Turning a statement description into a merchant name."""

from __future__ import annotations

import re
from functools import cache
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Iterable

__all__: list[str] = []

# A word with digits in it, or a card masked with stars: a reference, not part of a name.
_REFERENCE = re.compile(r"\S*(?:\d|\*{2})\S*")


@cache
def _prefix() -> re.Pattern[str]:
    """Return the pattern of the payment prefixes, compiled once."""
    from penzo._config import _IMPORTERS_FILE, _load_table

    prefixes = _load_table(_IMPORTERS_FILE, "descriptions")["payment_prefixes"]
    # The longest first, so "card payment to" is not cut short at "card payment".
    words = "|".join(re.escape(each) for each in sorted(prefixes, key=len, reverse=True))
    return re.compile(rf"^(?:(?:{words})\b[\s\-/:*]*)+", re.IGNORECASE)


@cache
def _bundled() -> tuple[tuple[re.Pattern[str], dict[str, Any]], ...]:
    """Return the shipped merchants with their patterns, compiled once."""
    from penzo._config import _MERCHANTS_FILE, _load_array

    return tuple((_pattern(each), each) for each in _load_array(_MERCHANTS_FILE, "merchant"))


def _pattern(merchant: dict[str, Any]) -> re.Pattern[str]:
    return _compiled(tuple(merchant["match"]))


@cache
def _compiled(match: tuple[str, ...]) -> re.Pattern[str]:
    """Compile once: Pro has far more merchants than Python's own pattern cache holds."""
    words = "|".join(re.escape(word) for word in match)
    return re.compile(rf"(?<![a-z])(?:{words})(?![a-z])", re.IGNORECASE)


def _find_bundled(
    description: str, extra: list[dict[str, Any]] | None = None
) -> dict[str, Any] | None:
    """Find a merchant among Penzo's own and those an add-on brings."""
    own = _first_match(description, _bundled())
    added = _first_match(
        description, ((_pattern(each), each) for each in extra or [] if each.get("match"))
    )
    # The longer match is the more exact: "tesco mobile" says more than "tesco".
    if added and (not own or added[0] > own[0]):
        return added[1]
    return own[1] if own else None


def _first_match(
    description: str, merchants: Iterable[tuple[re.Pattern[str], dict[str, Any]]]
) -> tuple[int, dict[str, Any]] | None:
    """Return the first merchant found in the description, with the length of the words found."""
    for pattern, merchant in merchants:
        if found := pattern.search(description):
            return len(found.group()), merchant
    return None


def _tidy(description: str) -> str:
    """Drop payment prefixes and references, for a merchant nothing recognises."""
    text = _prefix().sub("", description.strip())
    text = " ".join(_REFERENCE.sub(" ", text).split()).strip(" -/:*,.")
    return (text.title() if text.isupper() or text.islower() else text) or description.strip()
