"""The unlocked family of the request's token."""

from fastapi import APIRouter, status

from penzo_api._deps import _ClientDep, _RegistryDep, _SignedInDep
from penzo_api._routing import _CoreRoute
from penzo_api._schemas import (
    _Family,
    _Password,
    _PasswordChange,
    _RecoveryKey,
    _Region,
    _Session,
)

router = APIRouter(prefix="/session", route_class=_CoreRoute, tags=["session"])
_NO_CONTENT = status.HTTP_204_NO_CONTENT


@router.get("", summary="Show the unlocked family")
def show_session(signed_in: _SignedInDep, client: _ClientDep) -> _Session:
    """Return the family this token unlocks."""
    session = signed_in.session
    family = client.family.get(session.family.id) or session.family
    return _Session(
        family=_Family.model_validate(family),
        read_only=session.read_only,
        tax_region=session.tax_region,
    )


@router.delete("", summary="Lock the family", status_code=_NO_CONTENT)
def lock(signed_in: _SignedInDep, registry: _RegistryDep) -> None:
    """Lock the family and forget the token."""
    registry._close(signed_in.token)


@router.post("/password", summary="Change the password", status_code=_NO_CONTENT)
def change_password(body: _PasswordChange, signed_in: _SignedInDep, registry: _RegistryDep) -> None:
    """Change the family password and lock its other sessions."""
    session = signed_in.session
    session.change_password(
        body.current_password.get_secret_value(), body.new_password.get_secret_value()
    )
    registry._close_family(session.family.id, keep=signed_in.token)


@router.post("/recovery-key", summary="Replace the recovery key")
def new_recovery_key(body: _Password, signed_in: _SignedInDep) -> _RecoveryKey:
    """Return a new recovery key, shown once. The old one stops working."""
    key = signed_in.session.new_recovery_key(body.password.get_secret_value())
    return _RecoveryKey(recovery_key=key)


@router.put("/tax-region", summary="Set the main tax region", status_code=_NO_CONTENT)
def set_tax_region(body: _Region, signed_in: _SignedInDep) -> None:
    """Set the region new profiles start with."""
    signed_in.session.set_tax_region(body.tax_region)


@router.post("/primary", summary="Make this the primary family", status_code=_NO_CONTENT)
def set_primary(signed_in: _SignedInDep, client: _ClientDep) -> None:
    """The primary family stays editable when the plan allows fewer families."""
    client.family.set_primary(signed_in.session.family.id)
