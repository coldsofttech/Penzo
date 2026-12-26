"""Families: list, create, unlock and recover. These need no unlocked family."""

from fastapi import APIRouter, status

from penzo_api._deps import _ClientDep, _RegistryDep
from penzo_api._routing import _CoreRoute
from penzo_api._schemas import (
    _Created,
    _Credentials,
    _Family,
    _Recovery,
    _Reset,
    _Unlocked,
    _Valid,
)

router = APIRouter(prefix="/families", route_class=_CoreRoute, tags=["families"])


@router.get("", summary="List the families")
def list_families(client: _ClientDep) -> list[_Family]:
    """Names to choose from at sign-in."""
    return [_Family.model_validate(family) for family in client.family.list()]


@router.post("", summary="Create a family", status_code=status.HTTP_201_CREATED)
def create_family(body: _Credentials, client: _ClientDep) -> _Created:
    """Create a family. The recovery key in the answer is shown only this once."""
    created = client.family.create(body.name, body.password.get_secret_value())
    return _Created(
        family=_Family.model_validate(created.family), recovery_key=created.recovery_key
    )


@router.post("/unlock", summary="Sign in to a family")
def unlock(body: _Credentials, client: _ClientDep, registry: _RegistryDep) -> _Unlocked:
    """Unlock a family and return a token for it."""
    session = client.family.unlock(body.name, body.password.get_secret_value())
    answer = _Unlocked(
        family=_Family.model_validate(session.family),
        read_only=session.read_only,
        tax_region=session.tax_region,
        token="",
    )
    return answer.model_copy(update={"token": registry._open(session)})


@router.post("/recover", summary="Reset a password", status_code=status.HTTP_204_NO_CONTENT)
def recover(body: _Reset, client: _ClientDep, registry: _RegistryDep) -> None:
    """Set a new password with the recovery key. The family is locked everywhere."""
    family = client.family.recover(
        body.name, body.recovery_key.get_secret_value(), body.new_password.get_secret_value()
    )
    registry._close_family(family.id)


@router.post("/recovery-key/check", summary="Check a recovery key")
def check_recovery_key(body: _Recovery, client: _ClientDep) -> _Valid:
    """Say whether a recovery key works, without changing anything."""
    key = body.recovery_key.get_secret_value()
    return _Valid(valid=client.family.check_recovery_key(body.name, key))
