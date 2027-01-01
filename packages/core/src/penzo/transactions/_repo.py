"""The transactions of the signed-in profile, and the family's for the admin."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ._editing._add import _TransactionAdd
from ._editing._changes import _TransactionChanges
from ._editing._removing import _TransactionRemoval
from ._refunds._refunding import _TransactionRefunds
from ._reports._reports import _TransactionReports
from ._transfers._matching import _TransactionMatching

if TYPE_CHECKING:
    from ._model import Transaction, TransactionFilter, TransactionPage

__all__ = ["Transactions"]


class Transactions(
    _TransactionAdd,
    _TransactionChanges,
    _TransactionRemoval,
    _TransactionMatching,
    _TransactionRefunds,
    _TransactionReports,
):
    """Money movements. Get it from ``FamilySession.transactions``.

    Only the admin can list other profiles' transactions, and nobody can change them.
    """

    def list(
        self,
        wanted: TransactionFilter | None = None,
        *,
        page: int = 1,
        page_size: int = 50,
        sort: str = "date",
        descending: bool = True,
        everyone: bool = False,
    ) -> TransactionPage:
        """Return one page of transactions, with the count and totals of all that match.

        Args:
            wanted: Which to list. All of them when None.
            page: The page, from 1.
            page_size: How many on a page, at most 500.
            sort: ``"date"``, ``"amount"``, ``"merchant"``, ``"description"``,
                ``"category"``, ``"subcategory"``, ``"account"``, ``"note"``
                or ``"currency"``.
            descending: Newest or largest first.
            everyone: Every profile's accounts, not only your own. Admin only.

        Raises:
            TransactionError: If the page, sort or an amount is not allowed.
            NotAllowedError: If ``everyone`` is asked for by someone other than the admin.
        """
        from penzo._config import _LIMITS_FILE, _load_table

        from ._currency import _held_currencies
        from ._errors import TransactionError
        from ._model import TransactionFilter, TransactionPage
        from ._query._filters import _conditions
        from ._query._pick import _matched
        from ._query._read import _accounts, _rows
        from ._query._sort import _SORTS
        from ._query._totals import _totals

        largest = _load_table(_LIMITS_FILE, "most")["page_size"]
        if page < 1 or not 1 <= page_size <= largest or sort not in _SORTS:
            raise TransactionError("That page or sort order is not available.")
        accounts = _accounts(self._family, everyone)
        currencies = _held_currencies(accounts.values())
        wanted = wanted or TransactionFilter()
        conditions = _conditions(wanted, currencies, self._family, everyone=everyone)
        with self._family._sessions()() as session:
            if wanted.search and wanted.search.strip():
                conditions = _matched(session, list(accounts), conditions)
            totals = _totals(self._family, session, list(accounts), conditions, everyone=everyone)
            count = sum(each.count for each in totals)
            offset = (page - 1) * page_size
            items: tuple[Transaction, ...] = ()
            if offset < count:
                items = _rows(
                    session,
                    accounts,
                    conditions,
                    owner=self._family.profile_id,
                    sort=sort,
                    descending=descending,
                    offset=offset,
                    limit=page_size,
                )
        return TransactionPage(items, count, totals, page, page_size)

    def get(self, transaction_id: str) -> Transaction:
        """Return one of the profile's own transactions.

        Raises:
            TransactionNotFoundError: If the profile has no such transaction.
        """
        from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow
        from penzo.data._helpers import parse_id

        from ._errors import TransactionNotFoundError
        from ._query._read import _accounts, _rows

        accounts = _accounts(self._family, False)
        with self._family._sessions()() as session:
            found = _rows(
                session,
                accounts,
                [_TxnRow.id == parse_id(transaction_id)],
                owner=self._family.profile_id,
            )
        if not found:
            raise TransactionNotFoundError("Transaction not found.")
        return found[0]

    def merchant_names(self, *, everyone: bool = False) -> tuple[str, ...]:
        """Return the merchants that transactions name, to filter by."""
        from sqlalchemy import select

        from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow

        from ._query._read import _accounts

        query = select(_TxnRow.merchant).where(
            _TxnRow.account_id.in_(list(_accounts(self._family, everyone))),
            _TxnRow.deleted_at.is_(None),
            _TxnRow.merchant.is_not(None),
        )
        with self._family._sessions()() as session:
            names = session.scalars(query.distinct())
            return tuple(sorted((str(name) for name in names), key=str.casefold))
