"""The logged in family of the request's token."""

from fastapi import APIRouter, status

from penzo_api._deps import _ClientDep, _RegistryDep, _SignedInDep
from penzo_api._routing import _CoreRoute
from penzo_api.routers.v1._session._answer import (
    _describe,
)
from penzo_api.schemas.v1._families._models import (
    _FamilyTransfers,
    _MainCurrency,
    _MonthStartDay,
    _Region,
    _WeekStartDay,
)
from penzo_api.schemas.v1._session._models import (
    _Password,
    _PasswordChange,
    _RecoveryKey,
    _Session,
)

router = APIRouter(prefix="/session", route_class=_CoreRoute, tags=["session"])
_NO_CONTENT = status.HTTP_204_NO_CONTENT


@router.get("", summary="Show the logged in family")
def show_session(signed_in: _SignedInDep, client: _ClientDep) -> _Session:
    """Return the family and profile this token is logged in as."""
    session = signed_in.session
    return _describe(session, client.families.get(session.family.id))


@router.delete("", summary="Log out of the family", status_code=_NO_CONTENT)
def logout(signed_in: _SignedInDep, registry: _RegistryDep) -> None:
    """Log out of the family and forget the token."""
    registry._close(signed_in.token)


@router.get("/family/blocking-profiles", summary="Profiles to delete before the family")
def blocking_profiles(signed_in: _SignedInDep) -> list[str]:
    """Names of the other profiles, active or archived. Admin only."""
    return list(signed_in.session.profiles_blocking_deletion())


@router.post("/family/delete", summary="Delete the family (admin)", status_code=_NO_CONTENT)
def delete_family(body: _Password, signed_in: _SignedInDep, registry: _RegistryDep) -> None:
    """Permanently erase the family and its data, and log out. This cannot be undone."""
    family_id = signed_in.session.family.id
    signed_in.session.delete_family(body.password.get_secret_value())
    registry._close_family(family_id)


@router.post("/password", summary="Change the password", status_code=_NO_CONTENT)
def change_password(body: _PasswordChange, signed_in: _SignedInDep, registry: _RegistryDep) -> None:
    """Change the signed-in profile's password and log out its other sessions."""
    session = signed_in.session
    session.change_password(
        body.current_password.get_secret_value(), body.new_password.get_secret_value()
    )
    registry._close_profile(session.family.id, session.profile_id, keep=signed_in.token)


@router.post("/recovery-key", summary="Replace the recovery key")
def new_recovery_key(body: _Password, signed_in: _SignedInDep) -> _RecoveryKey:
    """Return a new recovery key, shown once. The old one stops working."""
    key = signed_in.session.new_recovery_key(body.password.get_secret_value())
    return _RecoveryKey(recovery_key=key)


@router.put("/tax-region", summary="Set the main tax region", status_code=_NO_CONTENT)
def set_tax_region(body: _Region, signed_in: _SignedInDep) -> None:
    """Set the region new profiles start with."""
    signed_in.session.set_tax_region(body.tax_region)


@router.put("/main-currency", summary="Set the main currency", status_code=_NO_CONTENT)
def set_main_currency(body: _MainCurrency, signed_in: _SignedInDep) -> None:
    """Admin only. Nothing already recorded is converted."""
    signed_in.session.set_main_currency(body.main_currency)


@router.put("/month-start-day", summary="Set the month start day", status_code=_NO_CONTENT)
def set_month_start_day(body: _MonthStartDay, signed_in: _SignedInDep) -> None:
    """Admin only. Months, quarters and years are counted from this day."""
    signed_in.session.set_month_start_day(body.month_start_day)


@router.put("/week-start-day", summary="Set the week start day", status_code=_NO_CONTENT)
def set_week_start_day(body: _WeekStartDay, signed_in: _SignedInDep) -> None:
    """Admin only. Weeks are counted from this day."""
    signed_in.session.set_week_start_day(body.week_start_day)


@router.put("/family-transfers", summary="Allow transfers between family", status_code=_NO_CONTENT)
def set_family_transfers(body: _FamilyTransfers, signed_in: _SignedInDep) -> None:
    """Admin only. Off until turned on."""
    signed_in.session.set_family_transfers(body.enabled)


@router.post("/primary", summary="Make this the primary family", status_code=_NO_CONTENT)
def set_primary(signed_in: _SignedInDep, client: _ClientDep) -> None:
    """The primary family stays editable when the plan allows fewer families."""
    signed_in.session.require_admin()
    client.families.set_primary(signed_in.session.family.id)
