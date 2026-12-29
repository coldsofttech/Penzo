"""Families: list, create, log in and recover. These need no logged in family."""

from fastapi import APIRouter, status

from penzo_api._deps import _ClientDep, _RegistryDep
from penzo_api._routing import _CoreRoute
from penzo_api.routers.v1._session._answer import (
    _describe,
)
from penzo_api.schemas.v1._families._models import (
    _Created,
    _Family,
    _FamilyRoom,
)
from penzo_api.schemas.v1._session._models import (
    _LoggedIn,
    _NewFamily,
    _Recovery,
    _Reset,
    _SignIn,
    _SignInProfile,
    _Valid,
)

router = APIRouter(prefix="/families", route_class=_CoreRoute, tags=["families"])


@router.get("", summary="List the families")
def list_families(client: _ClientDep) -> list[_Family]:
    """Names to choose from at sign-in."""
    return [_Family.model_validate(family) for family in client.families.list()]


@router.get("/availability", summary="Whether another family can be created")
def family_availability(client: _ClientDep) -> _FamilyRoom:
    """Lets a screen show the plan limit before asking for any details."""
    return _FamilyRoom(can_add=client.families.can_create())


@router.get("/{family_id}/profiles", summary="List who can sign in")
def list_sign_in_profiles(family_id: str, client: _ClientDep) -> list[_SignInProfile]:
    """Names and avatars to choose from. They are readable without a password."""
    return [_SignInProfile.model_validate(p) for p in client.families.sign_ins(family_id)]


@router.post("", summary="Create a family", status_code=status.HTTP_201_CREATED)
def create_family(body: _NewFamily, client: _ClientDep) -> _Created:
    """Create a family. The recovery key in the answer is shown only this once."""
    created = client.families.create(
        body.name, body.password.get_secret_value(), body.admin_name, body.date_of_birth
    )
    return _Created(
        family=_Family.model_validate(created.family), recovery_key=created.recovery_key
    )


@router.post("/login", summary="Sign in to a family")
def login(body: _SignIn, client: _ClientDep, registry: _RegistryDep) -> _LoggedIn:
    """Sign in as a profile and return a token."""
    session = client.families.login(body.name, body.password.get_secret_value(), body.profile_id)
    described = _describe(session)
    return _LoggedIn(**described.model_dump(), token=registry._open(session))


@router.post("/recover", summary="Reset a password", status_code=status.HTTP_204_NO_CONTENT)
def recover(body: _Reset, client: _ClientDep, registry: _RegistryDep) -> None:
    """Set a new password with the recovery key. The family is logged out everywhere."""
    family = client.families.recover(
        body.name, body.recovery_key.get_secret_value(), body.new_password.get_secret_value()
    )
    registry._close_family(family.id)


@router.post("/recovery-key/check", summary="Check a recovery key")
def check_recovery_key(body: _Recovery, client: _ClientDep) -> _Valid:
    """Say whether a recovery key works, without changing anything."""
    key = body.recovery_key.get_secret_value()
    return _Valid(valid=client.families.check_recovery_key(body.name, key))
