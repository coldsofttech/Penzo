"""The signed-in profile's accounts, and the family's for the admin."""

from datetime import date
from typing import Any

from fastapi import APIRouter, status
from penzo.accounts import AccountType, identifier_rules
from penzo.countries import country_codes
from penzo.money import currency_codes

from penzo_api._deps import _SignedInDep
from penzo_api._routing import _CoreRoute
from penzo_api.schemas.v1._accounts._models import (
    _Account,
    _AccountContents,
    _AccountCount,
    _AccountCreate,
    _AccountUpdate,
    _BalanceTrend,
    _OtherCurrencies,
    _Statement,
    _TransferTarget,
)

router = APIRouter(route_class=_CoreRoute, tags=["accounts"])


@router.get("/currencies", summary="List the known currencies")
def list_currencies() -> list[str]:
    """ISO codes an account can use."""
    return currency_codes()


@router.get("/countries", summary="List the known countries")
def list_countries() -> list[str]:
    """ISO codes an account or institution can use."""
    return country_codes()


@router.get("/accounts", summary="List accounts")
def list_accounts(
    signed_in: _SignedInDep, include_closed: bool = False, everyone: bool = False
) -> list[_Account]:
    """Return the signed-in profile's accounts, oldest first.

    With ``everyone``, the admin gets every profile's accounts.
    """
    accounts = signed_in.session.accounts.list(include_closed=include_closed, everyone=everyone)
    return [_Account.model_validate(account) for account in accounts]


@router.post("/accounts", summary="Add an account", status_code=status.HTTP_201_CREATED)
def create_account(body: _AccountCreate, signed_in: _SignedInDep) -> _Account:
    """Add a private account."""
    from penzo.accounts import AccountDetails

    details = body.model_dump()
    account = signed_in.session.accounts.create(
        AccountDetails(account_type=details.pop("type"), **details)
    )
    return _Account.model_validate(account)


@router.get("/accounts/availability", summary="Which account types can be added")
def account_availability(signed_in: _SignedInDep) -> dict[AccountType, bool]:
    """Lets a screen show the plan limit before asking for any details."""
    accounts = signed_in.session.accounts
    return {kind: accounts.has_free_slot(kind) for kind in AccountType}


@router.get("/accounts/transfer-targets", summary="Family accounts to transfer to")
def account_transfer_targets(signed_in: _SignedInDep) -> list[_TransferTarget]:
    """Other profiles' names and account names only. Empty unless the admin allows transfers."""
    targets = signed_in.session.accounts.transfer_targets()
    return [_TransferTarget.model_validate(target) for target in targets]


@router.get("/accounts/identifier-rules", summary="Rules for account numbers and bank codes")
def account_identifier_rules() -> dict[str, dict[str, dict[str, Any]]]:
    """Lets a screen check identifiers while they are typed."""
    return identifier_rules()


@router.get("/accounts/balance-trend", summary="How account balances moved (Pro)")
def balance_trend(
    signed_in: _SignedInDep,
    date_from: date | None = None,
    date_to: date | None = None,
    everyone: bool = False,
) -> list[_BalanceTrend]:
    """Each open account with an opening balance, from the start of the period to its end."""
    found = signed_in.session.accounts.balance_trend(
        date_from=date_from, date_to=date_to, everyone=everyone
    )
    return [_BalanceTrend.model_validate(each) for each in found]


@router.get("/accounts/{account_id}", summary="Get an account")
def get_account(account_id: str, signed_in: _SignedInDep) -> _Account:
    """Return one account."""
    return _Account.model_validate(signed_in.session.accounts.get(account_id))


@router.patch("/accounts/{account_id}", summary="Change an account")
def update_account(account_id: str, body: _AccountUpdate, signed_in: _SignedInDep) -> _Account:
    """Change only the fields that are sent."""
    changes = body.model_dump(exclude_unset=True)
    if "type" in changes:
        changes["account_type"] = changes.pop("type")
    return _Account.model_validate(signed_in.session.accounts.update(account_id, **changes))


@router.put("/accounts/{account_id}/currencies", summary="Set an account's other currencies (Pro)")
def set_account_currencies(
    account_id: str, body: _OtherCurrencies, signed_in: _SignedInDep
) -> _Account:
    """Replaces the currencies held besides the main one. Adding one needs Pro."""
    others = [each.model_dump() for each in body.currencies]
    return _Account.model_validate(signed_in.session.accounts.set_currencies(account_id, others))


@router.get("/accounts/{account_id}/statements", summary="List an account's statements")
def account_statements(account_id: str, signed_in: _SignedInDep) -> list[_Statement]:
    """The statements imported into the account, the latest period first."""
    found = signed_in.session.statements.list(account_id)
    return [_Statement.model_validate(each) for each in found]


@router.get("/accounts/{account_id}/contents", summary="What deleting an account removes")
def account_contents(account_id: str, signed_in: _SignedInDep) -> _AccountContents:
    """Show this before asking to confirm."""
    return _AccountContents.model_validate(signed_in.session.accounts.contents(account_id))


@router.delete(
    "/accounts/{account_id}", summary="Delete an account", status_code=status.HTTP_204_NO_CONTENT
)
def delete_account(account_id: str, signed_in: _SignedInDep) -> None:
    """Delete an account with its statements and transactions."""
    signed_in.session.accounts.delete(account_id)


@router.post("/accounts/{account_id}/close", summary="Close an account")
def close_account(account_id: str, signed_in: _SignedInDep) -> _Account:
    """Keep the history but stop counting the account against the plan."""
    return _Account.model_validate(signed_in.session.accounts.close(account_id))


@router.post("/accounts/{account_id}/reopen", summary="Reopen a closed account")
def reopen_account(account_id: str, signed_in: _SignedInDep) -> _Account:
    """Open an account again, when there is a free slot."""
    return _Account.model_validate(signed_in.session.accounts.reopen(account_id))


@router.get("/profiles/{profile_id}/accounts/count", summary="Count a profile's accounts")
def count_profile_accounts(profile_id: str, signed_in: _SignedInDep) -> _AccountCount:
    """Admin only. Says how many, never which, before removing a profile."""
    return _AccountCount(accounts=signed_in.session.accounts.count_for(profile_id))
