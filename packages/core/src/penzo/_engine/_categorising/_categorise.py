"""Rule-based categorisation."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from datetime import date
    from decimal import Decimal

    from sqlalchemy.orm import Session

    from penzo.rules import CategoryRules

    from ._model import Categorisation

__all__: list[str] = []


def _other_merchant() -> str:
    """Return what is stored when no merchant is recognised."""
    from typing import cast

    from penzo._config._files import _MERCHANTS_FILE
    from penzo._config._loader import _load_table

    return cast("str", _load_table(_MERCHANTS_FILE, "other_merchant"))


class _Categoriser:
    """The family's rules and merchants, read once to categorise any number of descriptions."""

    def __init__(self, rules: CategoryRules, session: Session) -> None:
        from penzo._db._vault_migrations._tables._category_tables import _CategoryRow, _MerchantRow
        from penzo._engine._learning._learn import _learned
        from penzo._engine._matching._builtin import _compile
        from penzo.merchants._fields._types import _all_types

        categories = rules._rows(session, _CategoryRow)
        self._usable = {row.id for row in categories}
        self._keys = {row.key: row.id for row in categories if row.key}
        self._extra = rules._family._families._addon_entries("merchants")
        self._session = session
        self._family = rules._family
        # A lapsed licence keeps the rules and learned choices, and uses neither.
        licensed = rules._family._families._learns_categories()
        self._learned = _learned(session) if licensed else {}
        self._accounts: dict[str, Any] = {}
        self._more = _compile(rules._family._families._addon_entries("category_rules"))
        self._types = {each.key for each in _all_types(rules._family)}
        # A merchant the family added wins over a shipped one; the longest name is most exact.
        from penzo._engine._text._keywords import _family_matcher

        rows = rules._rows(session, _MerchantRow)
        self._own = _family_matcher(rows)
        self._saved = {row.id: row for row in rows}
        ordered = rules._ordered(session) if licensed else []
        self._rules = [rule for rule in ordered if rule.enabled]

    def _account(self, account_id: str | None) -> Any:
        """Return the account's row, read once for any number of transactions."""
        from penzo._db._vault_migrations._tables._ledger_tables import _AccountRow

        if account_id is None:
            return None
        if account_id not in self._accounts:
            self._accounts[account_id] = self._session.get(_AccountRow, account_id)
        return self._accounts[account_id]

    def __call__(
        self,
        description: str,
        amount: Decimal | None,
        account_id: str | None,
        *,
        typed: bool = False,
        shop: str | None = None,
        when: date | None = None,
    ) -> Categorisation:
        """Work out the merchant and category.

        A hand entry (``typed``) that names no known merchant gets a general one, so that
        what was typed is not turned into a merchant.
        """
        from ._choose import _choose

        return _choose(self, description, amount, account_id, typed, shop, when)


def _prepare(rules: CategoryRules) -> None:
    """Bring the shipped categories and merchants up to date before categorising."""
    from penzo.categories._plans._plan import _sync_plan
    from penzo.merchants._shipped._seed import _sync_merchants

    _sync_plan(rules._family)
    _sync_merchants(rules._family)
