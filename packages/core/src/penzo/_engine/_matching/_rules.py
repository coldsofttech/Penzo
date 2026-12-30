"""Whether one of the family's rules matches a transaction."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from penzo.families import FamilySession

__all__: list[str] = []


def _within(rule: Any, amount: Any) -> bool:
    from decimal import Decimal

    if rule.min_amount is None and rule.max_amount is None:
        return True
    if amount is None:
        return False
    size = abs(amount)
    if rule.min_amount is not None and size < Decimal(rule.min_amount):
        return False
    return rule.max_amount is None or size <= Decimal(rule.max_amount)


def _applies(family: FamilySession, rule: Any, facts: dict[str, Any]) -> bool:
    """Check merchant, account and amount here; the add-on checks the text and the rest."""
    from penzo.addons._asked import _asked

    if rule.merchant and rule.merchant.casefold() != facts["merchant"].casefold():
        return False
    if rule.account_id and rule.account_id != facts["account_id"]:
        return False
    if not _within(rule, facts["amount"]):
        return False
    wanted = {"text": rule.text, "conditions": rule.conditions or {}}
    answer = _asked(family, "rule_matches", wanted, facts)
    if answer is None:
        text = (rule.text or "").casefold()
        return not rule.conditions and text in facts["description"].casefold()
    return answer is True
