"""Rule-based categorisation."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from decimal import Decimal

    from sqlalchemy.orm import Session

    from penzo.rules._repo import CategoryRules

    from ._model import Categorisation

__all__: list[str] = []


def _matches(
    rule: Any, description: str, merchant: str, amount: Decimal | None, account_id: str | None
) -> bool:
    from decimal import Decimal

    if rule.merchant and rule.merchant.casefold() != merchant.casefold():
        return False
    if rule.text and rule.text.casefold() not in description.casefold():
        return False
    if rule.account_id and rule.account_id != account_id:
        return False
    if rule.min_amount is None and rule.max_amount is None:
        return True
    if amount is None:
        return False
    size = abs(amount)
    if rule.min_amount is not None and size < Decimal(rule.min_amount):
        return False
    return rule.max_amount is None or size <= Decimal(rule.max_amount)


def _known_type(value: str | None, family: Any) -> str | None:
    """Drop a type Penzo doesn't have, which an add-on's merchant may carry."""
    from penzo.merchants._types import _all_types

    return value if value in {each.key for each in _all_types(family)} else None


def _categorise(
    rules: CategoryRules,
    session: Session,
    description: str,
    amount: Decimal | None,
    account_id: str | None,
) -> Categorisation:
    from penzo._db._vault_migrations._tables._category_tables import _CategoryRow, _MerchantRow
    from penzo.merchants._seed import _merchant_id

    from ._clean import _find_bundled, _tidy
    from ._model import Categorisation

    categories = rules._rows(session, _CategoryRow)
    usable = {row.id for row in categories}
    keys = {row.key: row.id for row in categories if row.key}
    bundled = _find_bundled(description, rules._family._families._addon_entries("merchants"))
    # A merchant the family added wins over a shipped one; the longest name is most exact.
    rows = rules._rows(session, _MerchantRow)
    # Shipped merchants match by their words, not their name; the family may have edited the row.
    own = sorted((row for row in rows if not row.system), key=lambda row: -len(row.name))
    custom = next((row for row in own if row.name.casefold() in description.casefold()), None)
    saved = None
    if bundled and not custom:
        wanted = _merchant_id(bundled["name"])
        saved = next((row for row in rows if row.id == wanted), None)
    found = custom or saved
    if found:
        merchant, kind = found.name, found.type
    elif bundled:
        merchant, kind = bundled["name"], _known_type(bundled.get("type"), rules._family)
    else:
        merchant, kind = _tidy(description), None

    for rule in rules._ordered(session):
        if rule.category_id in usable and _matches(rule, description, merchant, amount, account_id):
            what = rule.merchant or rule.text
            return Categorisation(merchant, rule.category_id, f"Your rule for {what}", kind)
    if custom and custom.category_id in usable:
        return Categorisation(merchant, custom.category_id, f"Your merchant {custom.name}", kind)
    if bundled:
        chosen = saved.category_id if saved else keys.get(bundled["category"])
        if chosen and chosen in usable:
            return Categorisation(merchant, chosen, f"Penzo's rule for {bundled['name']}", kind)
    return Categorisation(merchant, keys.get("other.uncategorised", ""), "No rule matched", kind)
