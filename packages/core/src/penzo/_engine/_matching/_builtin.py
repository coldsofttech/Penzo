"""Penzo's own rules, by the words of a description and which way the money went."""

from __future__ import annotations

from functools import cache
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    import re
    from decimal import Decimal

__all__: list[str] = []


def _compile(rules: list[dict[str, Any]]) -> tuple[tuple[re.Pattern[str], dict[str, Any]], ...]:
    """Ready rules for matching. One that is not well formed is left out."""
    import re

    found = []
    for rule in rules:
        words = rule.get("words", [])
        if not isinstance(words, list) or not _well_formed(rule):
            continue
        # Words are taken as text, never as a pattern of their own.
        parts = [
            r"\W+".join(map(re.escape, each.split()))
            for each in words
            if isinstance(each, str) and each.strip()
        ]
        # Only a rule tied to a type of account may match whatever the words are.
        if parts:
            pattern = rf"(?<!\w)(?:{'|'.join(parts)})(?!\w)"
            found.append((re.compile(pattern, re.IGNORECASE), rule))
        elif "words" not in rule and rule.get("account_type"):
            found.append((re.compile(""), rule))
    return tuple(found)


def _well_formed(rule: dict[str, Any]) -> bool:
    if rule.get("direction") not in ("in", "out", "any"):
        return False
    if not isinstance(rule.get("category"), str) or not isinstance(rule.get("merchant", ""), str):
        return False
    if any(not isinstance(rule.get(key, []), list) for key in ("country", "account_type")):
        return False
    bounds = (rule.get("min_amount", 0), rule.get("max_amount", 0))
    return all(isinstance(each, int | float) for each in bounds)


@cache
def _rules() -> tuple[tuple[re.Pattern[str], dict[str, Any]], ...]:
    from penzo._config import _BUILTIN_RULES_FILE, _load_array

    return _compile(_load_array(_BUILTIN_RULES_FILE, "rule"))


def _applies(rule: dict[str, Any], amount: Decimal | None, account: tuple[str, str] | None) -> bool:
    """Say whether the amount and the account's country and type suit the rule."""
    direction = None if not amount else "in" if amount > 0 else "out"
    if rule["direction"] not in ("any", direction):
        return False
    country, kind = account or (None, None)
    if "country" in rule and country not in rule["country"]:
        return False
    if "account_type" in rule and kind not in rule["account_type"]:
        return False
    if "min_amount" not in rule and "max_amount" not in rule:
        return True
    if amount is None:
        return False
    return bool(rule.get("min_amount", 0) <= abs(amount) <= rule.get("max_amount", float("inf")))


def _builtin(
    description: str,
    amount: Decimal | None,
    extra: tuple[tuple[re.Pattern[str], dict[str, Any]], ...] = (),
    account: tuple[str, str] | None = None,
) -> dict[str, Any] | None:
    """Return the rule for these words. ``account`` is its country and type.

    A rule that beats merchants wins, then one with words; otherwise the add-ons' rules,
    then Penzo's own, apply in order.
    """
    matched = [
        rule
        for pattern, rule in (*extra, *_rules())
        if _applies(rule, amount, account) and pattern.search(description)
    ]
    matched.sort(key=lambda rule: (not rule.get("first"), "words" not in rule))
    return matched[0] if matched else None
