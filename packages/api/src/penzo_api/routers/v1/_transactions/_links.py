"""Suggested transfers and refund links."""

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Query, status

from penzo_api._deps import _SignedInDep
from penzo_api._routing import _CoreRoute
from penzo_api.schemas.v1._transactions._links import (
    _RefundCandidates,
    _RefundLink,
    _TransferDays,
    _TransferPair,
    _TransferSuggestion,
    _TransferSuggestions,
)
from penzo_api.schemas.v1._transactions._models import (
    _Transaction,
)

router = APIRouter(route_class=_CoreRoute, tags=["transactions"])

_SUGGESTIONS = "/transactions/transfer-suggestions"
_DONE = status.HTTP_204_NO_CONTENT


@router.get(_SUGGESTIONS, summary="Pairs that look like transfers")
def get_transfer_suggestions(signed_in: _SignedInDep) -> _TransferSuggestions:
    """Pro. Nothing is linked until confirmed. ``available`` is false without it."""
    transactions = signed_in.session.transactions
    return _TransferSuggestions(
        available=transactions.can_suggest_transfers(),
        days=transactions.transfer_days(),
        items=[
            _TransferSuggestion.model_validate(each) for each in transactions.transfer_suggestions()
        ],
    )


@router.put(f"{_SUGGESTIONS}/days", summary="Set how far apart sides can be", status_code=_DONE)
def set_transfer_days(body: _TransferDays, signed_in: _SignedInDep) -> None:
    """Pro. From 0 to 14 days."""
    signed_in.session.transactions.set_transfer_days(body.days)


@router.post(f"{_SUGGESTIONS}/confirm", summary="Confirm a transfer", status_code=_DONE)
def confirm_transfer(body: _TransferPair, signed_in: _SignedInDep) -> None:
    """Pro. Both entries are kept and linked."""
    signed_in.session.transactions.confirm_transfer(body.out_id, body.in_id)


@router.post(f"{_SUGGESTIONS}/dismiss", summary="Dismiss a suggestion", status_code=_DONE)
def dismiss_transfer(body: _TransferPair, signed_in: _SignedInDep) -> None:
    """Pro. The pair is not suggested again."""
    signed_in.session.transactions.dismiss_transfer(body.out_id, body.in_id)


@router.get("/transactions/{transaction_id}/refund-candidates", summary="Payments to refund")
def get_refund_candidates(
    transaction_id: str,
    signed_in: _SignedInDep,
    search: Annotated[str | None, Query(max_length=200)] = None,
) -> _RefundCandidates:
    """Pro. Payments that money received could be a refund of."""
    transactions = signed_in.session.transactions
    found = transactions.refund_candidates(transaction_id, search=search)
    return _RefundCandidates(
        available=transactions.can_link_refunds(),
        items=[_Transaction.model_validate(each) for each in found],
    )


@router.get("/transactions/refund-candidates", summary="Payments a new refund could return")
def get_new_refund_candidates(
    signed_in: _SignedInDep,
    account_id: Annotated[str, Query(max_length=36)],
    amount_minor: Annotated[int, Query(gt=0, le=2**63 - 1)],
    on: Annotated[date, Query(alias="date")],
    search: Annotated[str | None, Query(max_length=200)] = None,
    currency: Annotated[str | None, Query(max_length=3)] = None,
) -> _RefundCandidates:
    """Pro. The same, for money received that is not added yet."""
    transactions = signed_in.session.transactions
    found = transactions.refund_candidates_for(
        account_id, amount_minor, on, search=search, currency=currency
    )
    return _RefundCandidates(
        available=transactions.can_link_refunds(),
        items=[_Transaction.model_validate(each) for each in found],
    )


@router.get("/transactions/{transaction_id}/refunds", summary="Refunds of a payment")
def get_refunds(transaction_id: str, signed_in: _SignedInDep) -> list[_Transaction]:
    """The refunds linked to a payment, newest first."""
    found = signed_in.session.transactions.refunds_of(transaction_id)
    return [_Transaction.model_validate(each) for each in found]


@router.put("/transactions/{transaction_id}/refund", summary="Link a refund to a payment")
def link_refund(transaction_id: str, body: _RefundLink, signed_in: _SignedInDep) -> _Transaction:
    """Pro. The refund takes the payment's category."""
    linked = signed_in.session.transactions.link_refund(transaction_id, body.payment_id)
    return _Transaction.model_validate(linked)


@router.delete("/transactions/{transaction_id}/refund", summary="Unlink a refund")
def unlink_refund(transaction_id: str, signed_in: _SignedInDep) -> _Transaction:
    """The refund gets its own category back."""
    unlinked = signed_in.session.transactions.unlink_refund(transaction_id)
    return _Transaction.model_validate(unlinked)
