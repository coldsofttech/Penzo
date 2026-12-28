"""The transactions of the signed-in profile's accounts, and the family's for the admin."""

import datetime as dt
from typing import Annotated, Literal

from fastapi import APIRouter, Query, status
from penzo.transactions import TransactionFilter

from penzo_api._deps import _SignedInDep
from penzo_api._routing import _CoreRoute
from penzo_api._transaction_schemas import (
    _BulkCategory,
    _BulkChanged,
    _CategorySpending,
    _MoneyFlow,
    _Transaction,
    _TransactionCreate,
    _TransactionPage,
    _TransactionUpdate,
    _TransferSummary,
)

router = APIRouter(route_class=_CoreRoute, tags=["transactions"])

_Text = Annotated[str | None, Query(max_length=200)]


@router.get("/transactions", summary="List transactions")
def list_transactions(
    signed_in: _SignedInDep,
    search: _Text = None,
    date_from: dt.date | None = None,
    date_to: dt.date | None = None,
    account_id: _Text = None,
    category_id: _Text = None,
    merchant: _Text = None,
    min_amount: _Text = None,
    max_amount: _Text = None,
    direction: Literal["in", "out"] | None = None,
    uncategorised: bool = False,
    no_merchant: bool = False,
    page: Annotated[int, Query(ge=1, le=1_000_000)] = 1,
    page_size: Annotated[int, Query(ge=1, le=500)] = 50,
    sort: Literal[
        "date",
        "amount",
        "merchant",
        "description",
        "category",
        "subcategory",
        "account",
        "note",
        "currency",
    ] = "date",
    descending: bool = True,
    everyone: bool = False,
) -> _TransactionPage:
    """Return one page, with the count and the totals by currency of everything that matches.

    With ``everyone``, the admin gets every profile's transactions.
    """
    transactions = signed_in.session.transactions
    wanted = TransactionFilter(
        search=search,
        date_from=date_from,
        date_to=date_to,
        account_id=account_id,
        category_id=category_id,
        merchant=merchant,
        min_amount=min_amount,
        max_amount=max_amount,
        direction=direction,
        uncategorised=uncategorised,
        no_merchant=no_merchant,
    )
    found = transactions.list(
        wanted,
        page=page,
        page_size=page_size,
        sort=sort,
        descending=descending,
        everyone=everyone,
    )
    answer = _TransactionPage.model_validate(found)
    answer.can_change_in_bulk = transactions.can_change_in_bulk()
    return answer


@router.post("/transactions", summary="Add a transaction", status_code=status.HTTP_201_CREATED)
def add_transaction(body: _TransactionCreate, signed_in: _SignedInDep) -> _Transaction:
    """Add a transaction by hand. A category and merchant left out are filled in."""
    added = signed_in.session.transactions.add(**body.model_dump())
    return _Transaction.model_validate(added)


@router.get("/transactions/merchants", summary="Merchants that transactions name")
def transaction_merchants(signed_in: _SignedInDep, everyone: bool = False) -> list[str]:
    """To filter by."""
    return list(signed_in.session.transactions.merchant_names(everyone=everyone))


@router.get("/transactions/spending", summary="Spending by category")
def transaction_spending(
    signed_in: _SignedInDep,
    date_from: dt.date | None = None,
    date_to: dt.date | None = None,
    everyone: bool = False,
    category_id: _Text = None,
) -> list[_CategorySpending]:
    """Money out by currency and top-level category, the largest first.

    With ``category_id``, by that category's subcategories instead.
    """
    found = signed_in.session.transactions.spending(
        date_from=date_from, date_to=date_to, everyone=everyone, category_id=category_id
    )
    return [_CategorySpending.model_validate(each) for each in found]


@router.get("/transactions/money", summary="Money in and out")
def transaction_money(
    signed_in: _SignedInDep,
    date_from: dt.date | None = None,
    date_to: dt.date | None = None,
    everyone: bool = False,
    by: Literal["month", "account", "institution", "category", "merchant"] | None = None,
) -> list[_MoneyFlow]:
    """Totals by currency, or a breakdown. By month, category and merchant needs Pro."""
    found = signed_in.session.transactions.money(
        date_from=date_from, date_to=date_to, everyone=everyone, by=by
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


@router.post("/transactions/category", summary="Change the category of many transactions")
def set_transaction_categories(body: _BulkCategory, signed_in: _SignedInDep) -> _BulkChanged:
    """Pro. All of them are changed, or none."""
    changed = signed_in.session.transactions.set_category(body.ids, body.category_id)
    return _BulkChanged(changed=changed)


@router.get("/transactions/{transaction_id}", summary="Get a transaction")
def get_transaction(transaction_id: str, signed_in: _SignedInDep) -> _Transaction:
    """Return one of the profile's own transactions."""
    return _Transaction.model_validate(signed_in.session.transactions.get(transaction_id))


@router.patch("/transactions/{transaction_id}", summary="Change a transaction")
def update_transaction(
    transaction_id: str, body: _TransactionUpdate, signed_in: _SignedInDep
) -> _Transaction:
    """Change only the fields that are sent. An imported date and amount are locked."""
    changes = body.model_dump(exclude_unset=True)
    updated = signed_in.session.transactions.update(transaction_id, **changes)
    return _Transaction.model_validate(updated)


@router.delete(
    "/transactions/{transaction_id}",
    summary="Delete a transaction",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_transaction(transaction_id: str, signed_in: _SignedInDep) -> None:
    """Delete a transaction that was added by hand."""
    signed_in.session.transactions.delete(transaction_id)
