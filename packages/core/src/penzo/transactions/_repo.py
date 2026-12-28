"""The transactions of the signed-in profile, and the family's for the admin."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ._add import _TransactionAdd
from ._bulk import _TransactionBulk
from ._changes import _TransactionChanges

if TYPE_CHECKING:
    import datetime as dt

    from ._model import CategorySpending, MoneyFlow, Transaction, TransactionFilter, TransactionPage
    from ._transfer_model import TransferSummary

__all__ = ["Transactions"]


class Transactions(_TransactionAdd, _TransactionChanges, _TransactionBulk):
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

        from ._errors import TransactionError
        from ._filters import _conditions
        from ._model import TransactionFilter, TransactionPage
        from ._read import _accounts, _rows, _totals
        from ._sort import _SORTS

        largest = _load_table(_LIMITS_FILE, "most")["page_size"]
        if page < 1 or not 1 <= page_size <= largest or sort not in _SORTS:
            raise TransactionError("That page or sort order is not available.")
        accounts = _accounts(self._family, everyone)
        currencies = sorted({account.currency for account in accounts.values()})
        conditions = _conditions(
            wanted or TransactionFilter(), currencies, self._family, everyone=everyone
        )
        with self._family._sessions()() as session:
            totals = _totals(session, list(accounts), conditions, everyone=everyone)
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
        from penzo.data import parse_id

        from ._errors import TransactionNotFoundError
        from ._read import _accounts, _rows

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

    def spending(
        self,
        *,
        date_from: dt.date | None = None,
        date_to: dt.date | None = None,
        everyone: bool = False,
        category_id: str | None = None,
    ) -> tuple[CategorySpending, ...]:
        """Return money out by currency and top-level category, the largest first.

        With ``category_id``, return it for that category's subcategories instead;
        money filed on the category itself is listed under its own id.

        Transfers between your own accounts are not spending.

        Raises:
            NotAllowedError: If ``everyone`` is asked for by someone other than the admin.
        """
        from ._spending import _spending

        return _spending(self._family, date_from, date_to, everyone, category_id)

    def money(
        self,
        *,
        date_from: dt.date | None = None,
        date_to: dt.date | None = None,
        everyone: bool = False,
        by: str | None = None,
    ) -> tuple[MoneyFlow, ...]:
        """Return money in and out by currency, in total or broken down.

        Args:
            by: ``"account"``, ``"institution"``, or with Pro ``"month"``, ``"category"``
                or ``"merchant"``. Totals only when None.

        Raises:
            TransactionError: If ``by`` is none of these.
            TransactionLimitError: If the plan does not include the breakdown.
            NotAllowedError: If ``everyone`` is asked for by someone other than the admin.
        """
        from ._money import _money

        return _money(self._family, date_from, date_to, everyone, by)

    def transfers(
        self,
        *,
        date_from: dt.date | None = None,
        date_to: dt.date | None = None,
        everyone: bool = False,
        limit: int = 10,
        by_route: bool = False,
    ) -> TransferSummary:
        """Return the transfers between your own accounts, newest first, and their totals.

        With ``everyone``, those between any of the family's accounts. ``by_route``, with
        Pro, also adds them up for each pair of accounts.

        Raises:
            TransactionLimitError: If the plan does not include the totals by route.
            NotAllowedError: If ``everyone`` is asked for by someone other than the admin.
        """
        from ._transfer_list import _transfers

        return _transfers(self._family, date_from, date_to, everyone, limit, by_route)

    def merchant_names(self, *, everyone: bool = False) -> tuple[str, ...]:
        """Return the merchants that transactions name, to filter by."""
        from sqlalchemy import select

        from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow

        from ._read import _accounts

        query = select(_TxnRow.merchant).where(
            _TxnRow.account_id.in_(list(_accounts(self._family, everyone))),
            _TxnRow.deleted_at.is_(None),
            _TxnRow.merchant.is_not(None),
        )
        with self._family._sessions()() as session:
            names = session.scalars(query.distinct())
            return tuple(sorted((str(name) for name in names), key=str.casefold))
