"""Choosing the merchant and category of one transaction."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from datetime import date
    from decimal import Decimal

    from ._categorise import _Categoriser
    from ._model import Categorisation

__all__: list[str] = []


def _choose(
    with_: _Categoriser,
    description: str,
    amount: Decimal | None,
    account_id: str | None,
    typed: bool,
    shop: str | None,
    when: date | None,
) -> Categorisation:
    """Apply the family's rules over what Penzo would choose without them."""
    from penzo._engine._matching._builtin import _builtin
    from penzo._engine._matching._rules import _applies
    from penzo._engine._text._clean import _find_bundled, _tidy
    from penzo.merchants._shipped._seed import _merchant_id

    from ._categorise import _other_merchant
    from ._without_rules import _without_rules

    bundled = _find_bundled(description, with_._extra)
    custom = with_._own(description)
    saved = None
    if bundled and not custom:
        saved = with_._saved.get(_merchant_id(bundled["name"]))
    found = custom or saved
    if found:
        merchant, kind = found.name, found.type
    elif bundled:
        # Drop a type Penzo doesn't have, which an add-on's merchant may carry.
        merchant = bundled["name"]
        kind = bundled.get("type") if bundled.get("type") in with_._types else None
    else:
        merchant, kind = _tidy(description), None

    account = with_._account(account_id)
    place = (account.country, account.type) if account else None
    builtin = _builtin(description, amount, with_._more, place)
    # What the family's rules compare stays the described name; this is what is kept.
    name = merchant
    if typed and not found and not bundled:
        name = (builtin or {}).get("merchant", _other_merchant())

    base = _without_rules(
        with_,
        description=description,
        amount=amount,
        account_id=account_id,
        shop=shop,
        when=when,
        merchant=merchant,
        name=name,
        kind=kind,
        custom=custom,
        saved=saved,
        bundled=bundled,
        builtin=builtin,
    )
    if not with_._rules:
        return base
    facts: dict[str, Any] = {
        "description": description,
        "merchant": merchant,
        "known_merchant": merchant if found or bundled else None,
        "merchant_type": kind,
        "amount": amount,
        "date": when,
        "account_id": account_id,
        "account_type": account.type if account else None,
        "currency": account.currency if account else None,
        "owner_id": account.profile_id if account else None,
        "category_id": base.category_id,
    }
    for rule in with_._rules:
        if rule.category_id in with_._usable and _applies(with_._family, rule, facts):
            return _ruled(rule, base)
    return base


def _ruled(rule: Any, base: Categorisation) -> Categorisation:
    from ._model import Categorisation

    actions = rule.actions or {}
    what = rule.merchant or rule.text
    return Categorisation(
        str(actions.get("merchant") or base.merchant),
        rule.category_id,
        f"Your rule for {what}" if what else "Your rule",
        base.merchant_type,
        actions.get("transfer_account_id"),
        actions.get("review") is True,
        rule.id,
    )
