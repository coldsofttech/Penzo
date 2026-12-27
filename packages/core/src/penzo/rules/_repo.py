"""The family's rules, and choosing a category with them."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from penzo._shared._review import _Reviewable

if TYPE_CHECKING:
    import builtins
    from decimal import Decimal

    from sqlalchemy.orm import Session

    from penzo._engine._model import Categorisation

    from ._model import RuleInfo

__all__ = ["CategoryRules"]


class CategoryRules(_Reviewable):
    """Rules that choose a category. Get it from ``FamilySession.category_rules``."""

    _label = "Rule"

    @staticmethod
    def _table() -> Any:
        from penzo._db._vault_migrations._tables._category_tables import _RuleRow

        return _RuleRow

    def list(self) -> builtins.list[RuleInfo]:
        """Return the rules the signed-in profile can use, newest first."""
        with self._family._sessions()() as session:
            return [self._to_info(row) for row in self._ordered(session)]

    def create(
        self,
        category_id: str,
        *,
        merchant: str | None = None,
        text: str | None = None,
        min_amount: Decimal | str | None = None,
        max_amount: Decimal | str | None = None,
        account_id: str | None = None,
    ) -> RuleInfo:
        """Add a rule. It needs a merchant or some text; every condition set must match."""
        from penzo.categories._plan import _sync_plan

        locked = _sync_plan(self._family)
        with self._write() as session:
            values = self._values(
                session, category_id, merchant, text, min_amount, max_amount, account_id, locked
            )
            row = self._new(**values)
            session.add(row)
        return self._to_info(row)

    def update(
        self,
        rule_id: str,
        category_id: str,
        *,
        merchant: str | None = None,
        text: str | None = None,
        min_amount: Decimal | str | None = None,
        max_amount: Decimal | str | None = None,
        account_id: str | None = None,
    ) -> RuleInfo:
        """Replace a rule's category and conditions."""
        from penzo.categories._plan import _sync_plan

        locked = _sync_plan(self._family)
        with self._write() as session:
            row = self._changeable(session, rule_id)
            # A rule keeps the category it has, whatever the plan.
            values = self._values(
                session,
                category_id,
                merchant,
                text,
                min_amount,
                max_amount,
                account_id,
                locked - {row.category_id},
            )
            for name, value in values.items():
                setattr(row, name, value)
        return self._to_info(row)

    def delete(self, rule_id: str) -> None:
        """Remove a rule."""
        from penzo.data import utc_now

        with self._write() as session:
            self._changeable(session, rule_id).deleted_at = utc_now()

    def categorise(
        self,
        description: str,
        *,
        amount: Decimal | None = None,
        account_id: str | None = None,
    ) -> Categorisation:
        """Choose a category: the family's rules, then its merchants, then the shipped ones."""
        from penzo._engine._categorise import _categorise
        from penzo.categories._plan import _sync_plan
        from penzo.merchants._seed import _sync_merchants

        _sync_plan(self._family)
        _sync_merchants(self._family)
        with self._family._sessions()() as session:
            return _categorise(self, session, description, amount, account_id)

    def _values(
        self,
        session: Session,
        category_id: str,
        merchant: str | None,
        text: str | None,
        min_amount: object,
        max_amount: object,
        account_id: str | None,
        locked: frozenset[str],
    ) -> dict[str, str | None]:
        from penzo._db._vault_migrations._tables._category_tables import _CategoryRow
        from penzo._engine._conditions import _conditions
        from penzo.categories._plan import _check_unlocked
        from penzo.data import parse_id

        values = _conditions(merchant, text, min_amount, max_amount)
        category = self._row(session, category_id, _CategoryRow)
        _check_unlocked(category, locked)
        values["category_id"] = category.id
        values["account_id"] = parse_id(account_id) if account_id else None
        return values

    def _ordered(self, session: Session) -> builtins.list[Any]:
        """The profile's own rules before the family's, newest first within each."""
        rows = sorted(self._rows(session), key=lambda row: row.created_at, reverse=True)
        return sorted(rows, key=lambda row: row.owner_id is None)

    def _title(self, session: Session, row: Any) -> str:
        return f"Rule for {row.merchant or row.text}"

    @staticmethod
    def _to_info(row: Any) -> RuleInfo:
        from decimal import Decimal

        from ._model import RuleInfo

        low, high = row.min_amount, row.max_amount
        return RuleInfo(
            id=row.id,
            category_id=row.category_id,
            merchant=row.merchant,
            text=row.text,
            min_amount=None if low is None else Decimal(low),
            max_amount=None if high is None else Decimal(high),
            account_id=row.account_id,
            shared=row.owner_id is None,
        )
