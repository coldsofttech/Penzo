"""Turning a statement description into a merchant name."""

from __future__ import annotations

import re
from functools import cache
from typing import Any

__all__: list[str] = []

_PREFIX = re.compile(
    r"^(?:(?:card (?:payment|purchase)(?: to)?|contactless|pos|upi|neft|imps|rtgs|ach"
    r"|direct debit|standing order|faster payment|dd|so|fpi|fpo|bgc)\b[\s\-/:*]*)+",
    re.IGNORECASE,
)
# A word with digits in it, or a card masked with stars: a reference, not part of a name.
_REFERENCE = re.compile(r"\S*(?:\d|\*{2})\S*")


@cache
def _bundled() -> tuple[tuple[re.Pattern[str], dict[str, Any]], ...]:
    """Return the shipped merchants with their patterns, compiled once."""
    from penzo._config import _MERCHANTS_FILE, _load_array

    found = []
    for merchant in _load_array(_MERCHANTS_FILE, "merchant"):
        words = "|".join(re.escape(word) for word in merchant["match"])
        found.append((re.compile(rf"(?<![a-z])(?:{words})(?![a-z])", re.IGNORECASE), merchant))
    return tuple(found)


def _find_bundled(description: str) -> dict[str, Any] | None:
    return next((each for pattern, each in _bundled() if pattern.search(description)), None)


def _tidy(description: str) -> str:
    """Drop payment prefixes and references, for a merchant nothing recognises."""
    text = _PREFIX.sub("", description.strip())
    text = " ".join(_REFERENCE.sub(" ", text).split()).strip(" -/:*,.")
    return (text.title() if text.isupper() or text.islower() else text) or description.strip()
