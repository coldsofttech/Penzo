"""The family's rules, and choosing a category with them."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from penzo._shared._review import _Reviewable

if TYPE_CHECKING:
    import builtins
    from decimal import Decimal
    from typing import Unpack

    from sqlalchemy.orm import Session

    from penzo._engine import Categorisation

    from .._shapes._fields import _RuleFields
    from .._shapes._model import RuleInfo

__all__ = ["CategoryRules"]


class CategoryRules(_Reviewable):
    """Rules that choose a category. Get it from ``FamilySession.category_rules``."""

    _label = "Rule"
    _notice = "rule_approval"
    _notice_entries = "_rule_entries"

    @staticmethod
    def _table() -> Any:
        from penzo._db._vault_migrations._tables._category_tables import _RuleRow

        return _RuleRow

    def _require_pro(self) -> None:
        from penzo.categories._errors import CategoryLimitError

        if not self._family._families._learns_categories():
            raise CategoryLimitError("Categorisation rules need Pro.")

    def list(self) -> builtins.list[RuleInfo]:
        """Return the rules the signed-in profile can use, newest first."""
        with self._family._sessions()() as session:
            return [self._to_info(row) for row in self._ordered(session)]

    def create(self, category_id: str, **rule: Unpack[_RuleFields]) -> RuleInfo:
        """Add a rule. Pro.

        Args:
            category_id: What the rule gives.
            rule: ``merchant``, ``text`` (words separated by commas, any of which matches),
                ``min_amount``, ``max_amount``, ``account_id``, ``conditions``, ``actions``
                and ``enabled``. At least one condition; every one set must match.
        """
        from penzo.categories._plans._plan import _sync_plan

        self._require_pro()
        locked = _sync_plan(self._family)
        with self._write() as session:
            row = self._new(**self._values(session, category_id, locked, **rule))
            session.add(row)
        return self._to_info(row)

    def update(self, rule_id: str, category_id: str, **rule: Unpack[_RuleFields]) -> RuleInfo:
        """Replace a rule's category, conditions and actions. Pro."""
        from penzo.categories._plans._plan import _sync_plan

        self._require_pro()
        locked = _sync_plan(self._family)
        with self._write() as session:
            row = self._changeable(session, rule_id)
            # A rule keeps the category it has, whatever the plan.
            values = self._values(session, category_id, locked - {row.category_id}, **rule)
            for name, value in values.items():
                setattr(row, name, value)
        return self._to_info(row)

    def reorder(self, rule_ids: builtins.list[str]) -> None:
        """Try the rules in this order. An earlier one wins where two match. Pro."""
        self._require_pro()
        with self._write() as session:
            for position, rule_id in enumerate(rule_ids):
                self._changeable(session, rule_id).position = position

    def delete(self, rule_id: str) -> None:
        """Remove a rule."""
        from penzo.data._helpers import utc_now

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
        from penzo._engine import _Categoriser, _prepare

        _prepare(self)
        with self._family._sessions()() as session:
            return _Categoriser(self, session)(description, amount, account_id)

    def _values(
        self,
        session: Session,
        category_id: str,
        locked: frozenset[str],
        *,
        merchant: str | None = None,
        text: str | None = None,
        min_amount: object = None,
        max_amount: object = None,
        account_id: str | None = None,
        conditions: object = None,
        actions: object = None,
        enabled: bool = True,
    ) -> dict[str, Any]:
        from penzo._db._vault_migrations._tables._category_tables import _CategoryRow
        from penzo._engine import _conditions
        from penzo.categories._plans._plan import _check_unlocked
        from penzo.data._helpers import parse_id

        from .._shapes._values import _actions_of, _conditions_of

        further = _conditions_of(conditions)
        other = bool(further or account_id)
        values: dict[str, Any] = _conditions(merchant, text, min_amount, max_amount, other)
        category = self._row(session, category_id, _CategoryRow)
        _check_unlocked(category, locked)
        values["category_id"] = category.id
        values["account_id"] = parse_id(account_id) if account_id else None
        values["conditions"] = further
        values["actions"] = _actions_of(actions)
        values["enabled"] = enabled is not False
        return values

    def _ordered(self, session: Session) -> builtins.list[Any]:
        """The profile's own rules before the family's, each in the order given, newest first."""
        rows = sorted(self._rows(session), key=lambda row: row.created_at, reverse=True)
        rows.sort(key=lambda row: -1 if row.position is None else row.position)
        return sorted(rows, key=lambda row: row.owner_id is None)

    def _title(self, session: Session, row: Any) -> str:
        what = row.merchant or row.text
        return f"Rule for {what}" if what else "Rule"

    @staticmethod
    def _to_info(row: Any) -> RuleInfo:
        from decimal import Decimal

        from .._shapes._model import RuleInfo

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
            conditions=dict(row.conditions or {}),
            actions=dict(row.actions or {}),
            enabled=row.enabled,
        )
