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

    return tuple((_pattern(each), each) for each in _load_array(_MERCHANTS_FILE, "merchant"))


def _pattern(merchant: dict[str, Any]) -> re.Pattern[str]:
    words = "|".join(re.escape(word) for word in merchant["match"])
    return re.compile(rf"(?<![a-z])(?:{words})(?![a-z])", re.IGNORECASE)


def _find_bundled(
    description: str, extra: list[dict[str, Any]] | None = None
) -> dict[str, Any] | None:
    """Find a merchant among Penzo's own and those an add-on brings."""
    for pattern, merchant in _bundled():
        if pattern.search(description):
            return merchant
    for merchant in extra or []:
        if merchant.get("match") and _pattern(merchant).search(description):
            return merchant
    return None


def _tidy(description: str) -> str:
    """Drop payment prefixes and references, for a merchant nothing recognises."""
    text = _PREFIX.sub("", description.strip())
    text = " ".join(_REFERENCE.sub(" ", text).split()).strip(" -/:*,.")
    return (text.title() if text.isupper() or text.islower() else text) or description.strip()
