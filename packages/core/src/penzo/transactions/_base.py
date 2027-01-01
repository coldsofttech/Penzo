"""Base of ``Transactions``: finding what the profile may change."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from penzo.families import FamilySession

__all__: list[str] = []


class _TransactionStore:
    """Changes are limited to the accounts the signed-in profile owns and can edit."""

    def __init__(self, family: FamilySession) -> None:
        self._family = family

    def _check_writable(self, account_id: str) -> None:
        from penzo.accounts import ReadOnlyAccountError

        if self._family.accounts.get(account_id).read_only:
            raise ReadOnlyAccountError("This account is read-only on the current plan.")

    def _remember(
        self,
        session: Session,
        keys: set[tuple[str, str]],
        category_id: str | None,
        merchant: str | None = None,
    ) -> None:
        """Remember a changed category or merchant for later, where the plan does."""
        from penzo._engine import _learn

        from ._query._filters import _uncategorised

        if self._family._families._learns_categories():
            _learn(self._family, session, keys, category_id or _uncategorised(), merchant)

    def _mark_reviewed(self, session: Session) -> None:
        """Remember that the profile corrected a merchant or category itself."""
        from penzo.families._home._started import _mark_reviewed

        _mark_reviewed(session, self._family.profile_id)

    def _found(self, session: Session, txn_id: str) -> tuple[Any, Any]:
        """Return one of the profile's own transactions and its line."""
        from sqlalchemy import select

        from penzo._db._vault_migrations._tables._ledger_tables import (
            _AccountRow,
            _TxnLineRow,
            _TxnRow,
        )
        from penzo.data._helpers import parse_id

        from ._errors import TransactionNotFoundError

        query = (
            select(_TxnRow, _TxnLineRow)
            .join(_TxnLineRow, _TxnLineRow.txn_id == _TxnRow.id)
            .join(_AccountRow, _AccountRow.id == _TxnRow.account_id)
            .where(
                _TxnRow.id == parse_id(txn_id),
                _TxnRow.deleted_at.is_(None),
                _AccountRow.deleted_at.is_(None),
                _AccountRow.profile_id == self._family.profile_id,
            )
        )
        found = session.execute(query).first()
        if found is None:
            raise TransactionNotFoundError("Transaction not found.")
        return found[0], found[1]

    def _category(self, session: Session, category_id: str, locked: frozenset[str]) -> str:
        """Return the id of a category the profile can put a transaction in."""
        from penzo._db._vault_migrations._tables._category_tables import _CategoryRow
        from penzo.categories._plans._plan import _check_unlocked

        row = self._family.category_rules._row(session, category_id, _CategoryRow)
        _check_unlocked(row, locked)
        self._check_allowed(str(row.id))
        return str(row.id)

    def _check_allowed(self, category_id: str) -> None:
        from ._errors import TransactionError
        from ._transfers._transfer_categories import _family_category, _fee_category

        if category_id == _fee_category():
            raise TransactionError("FX fee is only for the fee of a transfer.")
        if category_id == _family_category() and not self._family.family_transfers:
            raise TransactionError("The admin has not turned on transfers between family accounts.")
