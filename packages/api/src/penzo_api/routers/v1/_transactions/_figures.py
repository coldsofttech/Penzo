"""Figures over transactions: spending, money in and out, and transfers."""

import datetime as dt
from typing import Annotated, Literal

from fastapi import APIRouter, Query

from penzo_api._deps import _SignedInDep
from penzo_api._routing import _CoreRoute
from penzo_api.schemas.v1._transactions._models import (
    _CategorySpending,
    _MerchantSpending,
    _MoneyFlow,
    _TransferSummary,
)

router = APIRouter(route_class=_CoreRoute)

_Text = Annotated[str | None, Query(max_length=200)]


@router.get("/transactions/spending", summary="Spending by category")
def transaction_spending(
    signed_in: _SignedInDep,
    date_from: dt.date | None = None,
    date_to: dt.date | None = None,
    everyone: bool = False,
    category_id: _Text = None,
    merchant: _Text = None,
) -> list[_CategorySpending]:
    """Money out by currency and top-level category, the largest first.

    With ``category_id``, by that category's subcategories instead. ``merchant`` keeps
    that merchant's money, or when empty the money naming none.
    """
    found = signed_in.session.transactions.spending(
        date_from=date_from,
        date_to=date_to,
        everyone=everyone,
        category_id=category_id,
        merchant=merchant,
    )
    return [_CategorySpending.model_validate(each) for each in found]


@router.get("/transactions/spending/merchants", summary="Spending by merchant")
def transaction_merchant_spending(
    signed_in: _SignedInDep,
    date_from: dt.date | None = None,
    date_to: dt.date | None = None,
    everyone: bool = False,
) -> list[_MerchantSpending]:
    """Money out by currency and merchant, the largest first. The name is empty for none."""
    found = signed_in.session.transactions.merchant_spending(
        date_from=date_from, date_to=date_to, everyone=everyone
    )
    return [_MerchantSpending.model_validate(each) for each in found]


@router.get("/transactions/money", summary="Money in and out")
def transaction_money(
    signed_in: _SignedInDep,
    date_from: dt.date | None = None,
    date_to: dt.date | None = None,
    everyone: bool = False,
    by: Literal["month", "account", "institution", "category", "merchant"] | None = None,
    category_id: str | None = None,
    account_id: _Text = None,
) -> list[_MoneyFlow]:
    """Totals by currency, or a breakdown. By month, category and merchant needs Pro."""
    found = signed_in.session.transactions.money(
        date_from=date_from,
        date_to=date_to,
        everyone=everyone,
        by=by,
        category_id=category_id,
        account_id=account_id,
    )
    return [_MoneyFlow.model_validate(each) for each in found]


@router.get("/transactions/transfers", summary="Transfers between your own accounts")
def transaction_transfers(
    signed_in: _SignedInDep,
    date_from: dt.date | None = None,
    date_to: dt.date | None = None,
    everyone: bool = False,
    limit: Annotated[int, Query(ge=1, le=50)] = 10,
    by: Literal["route"] | None = None,
) -> _TransferSummary:
    """The latest, with the period's totals. By route, the totals of each pair, needs Pro."""
    found = signed_in.session.transactions.transfers(
        date_from=date_from,
        date_to=date_to,
        everyone=everyone,
        limit=limit,
        by_route=by == "route",
    )
    return _TransferSummary.model_validate(found)
