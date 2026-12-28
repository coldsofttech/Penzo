"""Rule-based categorisation."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from decimal import Decimal

    from sqlalchemy.orm import Session

    from penzo.rules._repo import CategoryRules

    from ._model import Categorisation

__all__: list[str] = []


# What is stored when no merchant is recognised.
_OTHER_MERCHANT = "Other"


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


class _Categoriser:
    """The family's rules and merchants, read once to categorise any number of descriptions."""

    def __init__(self, rules: CategoryRules, session: Session) -> None:
        from penzo._db._vault_migrations._tables._category_tables import _CategoryRow, _MerchantRow
        from penzo.merchants._types import _all_types

        from ._builtin import _compile
        from ._learn import _learned

        categories = rules._rows(session, _CategoryRow)
        self._usable = {row.id for row in categories}
        self._keys = {row.key: row.id for row in categories if row.key}
        self._extra = rules._family._families._addon_entries("merchants")
        self._session = session
        licensed = rules._family._families._learns_categories()
        self._learned = _learned(session) if licensed else {}
        self._accounts: dict[str, tuple[str, str] | None] = {}
        self._more = _compile(rules._family._families._addon_entries("category_rules"))
        self._types = {each.key for each in _all_types(rules._family)}
        # A merchant the family added wins over a shipped one; the longest name is most exact.
        rows = rules._rows(session, _MerchantRow)
        # Shipped merchants match by their words, not their name; the family may have edited one.
        self._own = sorted((r for r in rows if not r.system), key=lambda r: -len(r.name))
        self._saved = {row.id: row for row in rows}
        self._rules = rules._ordered(session)

    def _account(self, account_id: str | None) -> tuple[str, str] | None:
        """Return the account's country and type, read once for any number of rows."""
        from penzo._db._vault_migrations._tables._ledger_tables import _AccountRow

        if account_id is None:
            return None
        if account_id not in self._accounts:
            row = self._session.get(_AccountRow, account_id)
            self._accounts[account_id] = (row.country, row.type) if row else None
        return self._accounts[account_id]

    def __call__(
        self,
        description: str,
        amount: Decimal | None,
        account_id: str | None,
        *,
        typed: bool = False,
        shop: str | None = None,
    ) -> Categorisation:
        """Work out the merchant and category.

        A hand entry (``typed``) that names no known merchant gets a general one, so that
        what was typed is not turned into a merchant.
        """
        from penzo.merchants._seed import _merchant_id

        from ._builtin import _builtin
        from ._clean import _find_bundled, _tidy
        from ._learn import _direction, _name
        from ._model import Categorisation

        bundled = _find_bundled(description, self._extra)
        folded = description.casefold()
        custom = next((r for r in self._own if r.name.casefold() in folded), None)
        saved = None
        if bundled and not custom:
            saved = self._saved.get(_merchant_id(bundled["name"]))
        found = custom or saved
        if found:
            merchant, kind = found.name, found.type
        elif bundled:
            # Drop a type Penzo doesn't have, which an add-on's merchant may carry.
            merchant = bundled["name"]
            kind = bundled.get("type") if bundled.get("type") in self._types else None
        else:
            merchant, kind = _tidy(description), None

        builtin = _builtin(description, amount, self._more, self._account(account_id))
        # What the family's rules compare stays the described name; this is what is kept.
        name = merchant
        if typed and not found and not bundled:
            name = (builtin or {}).get("merchant", _OTHER_MERCHANT)

        usable = self._usable
        for rule in self._rules:
            if rule.category_id in usable and _matches(
                rule, description, merchant, amount, account_id
            ):
                what = rule.merchant or rule.text
                return Categorisation(name, rule.category_id, f"Your rule for {what}", kind)
        way = _direction(amount)
        for said in (shop, merchant, description):
            chosen = self._learned.get((way, _name(said))) if self._learned else None
            if chosen is not None and chosen in usable:
                return Categorisation(name, chosen, "Your earlier choice", kind)
        if custom and custom.category_id in usable:
            reason = f"Your merchant {custom.name}"
            return Categorisation(name, custom.category_id, reason, kind)
        chosen = self._keys.get(builtin["category"]) if builtin else None
        ruled = None
        if chosen and chosen in usable:
            ruled = Categorisation(name, chosen, "Penzo's rule for these words", kind)
        if ruled and builtin and builtin.get("first"):
            return ruled
        if bundled:
            chosen = saved.category_id if saved else self._keys.get(bundled["category"])
            if chosen and chosen in usable:
                reason = f"Penzo's rule for {bundled['name']}"
                return Categorisation(name, chosen, reason, kind)
        if ruled:
            return ruled
        fallback = self._keys.get("other.uncategorised", "")
        if amount and amount > 0:
            fallback = self._keys.get("income.other_income", fallback)
        return Categorisation(name, fallback, "No rule matched", kind)


def _prepare(rules: CategoryRules) -> None:
    """Bring the shipped categories and merchants up to date before categorising."""
    from penzo.categories._plan import _sync_plan
    from penzo.merchants._seed import _sync_merchants

    _sync_plan(rules._family)
    _sync_merchants(rules._family)
