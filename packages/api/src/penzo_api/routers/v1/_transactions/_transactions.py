"""The transactions of the signed-in profile's accounts, and the family's for the admin."""

import datetime as dt
from typing import Annotated, Literal

from fastapi import APIRouter, Query, status
from penzo.transactions import TransactionFilter

from penzo_api._deps import _SignedInDep
from penzo_api._routing import _CoreRoute
from penzo_api.routers.v1._transactions._figures import _Text
from penzo_api.routers.v1._transactions._figures import router as figures
from penzo_api.schemas.v1._transactions._models import (
    _ImportedStatement,
    _Transaction,
    _TransactionCreate,
    _TransactionPage,
    _TransactionUpdate,
)

router = APIRouter(route_class=_CoreRoute, tags=["transactions"])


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
    return _TransactionPage.model_validate(found)


@router.post("/transactions", summary="Add a transaction", status_code=status.HTTP_201_CREATED)
def add_transaction(body: _TransactionCreate, signed_in: _SignedInDep) -> _Transaction:
    """Add a transaction by hand. A category and merchant left out are filled in."""
    added = signed_in.session.transactions.add(**body.model_dump())
    return _Transaction.model_validate(added)


@router.get("/transactions/merchants", summary="Merchants that transactions name")
def transaction_merchants(signed_in: _SignedInDep, everyone: bool = False) -> list[str]:
    """To filter by."""
    return list(signed_in.session.transactions.merchant_names(everyone=everyone))


# Before the routes by ID, which would otherwise take these paths.
router.include_router(figures)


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


@router.get("/transactions/{transaction_id}/import", summary="Get a transaction's import")
def get_import(transaction_id: str, signed_in: _SignedInDep) -> _ImportedStatement:
    """What is left of the statement a transaction was imported from."""
    found = signed_in.session.transactions.import_of(transaction_id)
    return _ImportedStatement.model_validate(found)


@router.delete(
    "/transactions/{transaction_id}",
    summary="Delete a transaction",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_transaction(transaction_id: str, signed_in: _SignedInDep) -> None:
    """Delete a transaction, whether it was added by hand or imported."""
    signed_in.session.transactions.delete(transaction_id)
