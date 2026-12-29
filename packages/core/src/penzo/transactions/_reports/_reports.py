"""Figures over a period: spending, money in and out, and transfers."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .._base import _TransactionStore

if TYPE_CHECKING:
    import datetime as dt

    from .._model import (
        CategorySpending,
        DailyTotals,
        MerchantSpending,
        MoneyFlow,
        TransactionFilter,
    )
    from .._transfers._transfer_model import TransferSummary

__all__: list[str] = []


class _TransactionReports(_TransactionStore):
    """Mixin for figures."""

    def spending(
        self,
        *,
        date_from: dt.date | None = None,
        date_to: dt.date | None = None,
        everyone: bool = False,
        category_id: str | None = None,
        merchant: str | None = None,
    ) -> tuple[CategorySpending, ...]:
        """Return money out by currency and top-level category, the largest first.

        With ``category_id``, return it for that category's subcategories instead;
        money filed on the category itself is listed under its own id. With ``merchant``,
        count only that merchant's money, or with "" the money that names none.

        Transfers between your own accounts are not spending. A linked refund takes away
        from its category, which can then be negative.

        Raises:
            NotAllowedError: If ``everyone`` is asked for by someone other than the admin.
        """
        from ._spending import _spending

        return _spending(self._family, date_from, date_to, everyone, category_id, merchant)

    def merchant_spending(
        self,
        *,
        date_from: dt.date | None = None,
        date_to: dt.date | None = None,
        everyone: bool = False,
    ) -> tuple[MerchantSpending, ...]:
        """Return money out by currency and merchant, the largest first.

        It counts what ``spending`` counts.

        Raises:
            NotAllowedError: If ``everyone`` is asked for by someone other than the admin.
        """
        from ._spending import _merchant_spending

        return _merchant_spending(self._family, date_from, date_to, everyone)

    def daily_totals(
        self, wanted: TransactionFilter | None = None, *, everyone: bool = False
    ) -> tuple[DailyTotals, ...]:
        """Return money in and out of the filtered transactions, by day and currency.

        It counts what the totals of ``list`` count.
        """
        from ._daily import _daily

        return _daily(self._family, wanted, everyone)

    def money(
        self,
        *,
        date_from: dt.date | None = None,
        date_to: dt.date | None = None,
        everyone: bool = False,
        by: str | None = None,
        category_id: str | None = None,
        account_id: str | None = None,
    ) -> tuple[MoneyFlow, ...]:
        """Return money in and out by currency, in total or broken down.

        Args:
            by: ``"account"``, ``"institution"``, or with Pro ``"month"``, ``"category"``
                or ``"merchant"``. Totals only when None.
            category_id: Only money filed on this category or its subcategories.
            account_id: Only this account's money.

        Raises:
            TransactionError: If ``by`` is none of these.
            TransactionLimitError: If the plan does not include the breakdown.
            NotAllowedError: If ``everyone`` is asked for by someone other than the admin.
        """
        from ._money import _money

        return _money(self._family, date_from, date_to, everyone, by, category_id, account_id)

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
        from .._transfers._transfer_list import _transfers

        return _transfers(self._family, date_from, date_to, everyone, limit, by_route)
