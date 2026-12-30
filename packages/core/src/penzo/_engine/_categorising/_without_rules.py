"""What Penzo chooses when none of the family's rules applies."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ._categorise import _Categoriser
    from ._model import Categorisation

__all__: list[str] = []


def _without_rules(with_: _Categoriser, **seen: Any) -> Categorisation:
    """Choose from learned choices, the family's merchants, then what Penzo ships."""
    from penzo._engine._learning._learn import _direction, _recall

    from ._model import Categorisation

    amount, merchant, kind = seen["amount"], seen["merchant"], seen["kind"]
    name, custom, bundled = seen["name"], seen["custom"], seen["bundled"]
    builtin, account_id = seen["builtin"], seen["account_id"]
    usable = with_._usable

    def give(category: str, reason: str, called: str = name) -> Categorisation:
        return Categorisation(called, category, reason, kind)

    if with_._learned:
        for said in (seen["shop"], merchant, seen["description"]):
            past = _recall(with_._family, with_._learned, _direction(amount), said)
            if past is not None and past[0] in usable:
                return give(past[0], "Your earlier choice", past[1] or name)
    if custom and custom.category_id in usable:
        return give(custom.category_id, f"Your merchant {custom.name}")
    chosen = with_._keys.get(builtin["category"]) if builtin else None
    ruled = None
    if chosen and chosen in usable:
        ruled = give(chosen, "Penzo's rule for these words")
    if ruled and builtin and builtin.get("first"):
        return ruled
    known = bool(custom or bundled)
    if known and not builtin and account_id and amount and amount > 0:
        from ._refunding import _refunded

        back = _refunded(with_._family, with_._session, merchant, account_id, amount, seen["when"])
        if back and back in usable:
            return give(back, f"Refund from {merchant}")
    if bundled:
        saved = seen["saved"]
        chosen = saved.category_id if saved else with_._keys.get(bundled["category"])
        if chosen and chosen in usable:
            return give(chosen, f"Penzo's rule for {bundled['name']}")
    if ruled:
        return ruled
    fallback = with_._keys.get("other.uncategorised", "")
    if amount and amount > 0:
        fallback = with_._keys.get("income.other_income", fallback)
    return give(fallback, "No rule matched")
