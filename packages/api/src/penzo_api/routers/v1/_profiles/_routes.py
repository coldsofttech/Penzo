"""Profiles of the logged in family. They are not a security boundary."""

from datetime import date

from fastapi import APIRouter, status
from penzo.families import FamilySession
from penzo.profiles import Profile, ProfileNotFoundError

from penzo_api._deps import _ClientDep, _RegistryDep, _SignedInDep
from penzo_api._routing import _CoreRoute
from penzo_api.schemas.v1._profiles._models import (
    _Age,
    _Profile,
    _ProfileAdded,
    _ProfileCreate,
    _ProfileRestored,
    _ProfileRoom,
    _ProfileUpdate,
    _TemporaryPassword,
)
from penzo_api.schemas.v1._session._models import _Password

router = APIRouter(route_class=_CoreRoute, tags=["profiles"])


def _answer(session: FamilySession, profile: Profile) -> _Profile:
    return _Profile(
        id=profile.id,
        name=profile.name,
        type=profile.type,
        avatar=profile.avatar,
        tax_region=profile.tax_region,
        date_of_birth=profile.date_of_birth,
        created_at=profile.created_at,
        archived_at=profile.archived_at,
        read_only=session.profiles.is_read_only(profile.id),
    )


def _find(session: FamilySession, profile_id: str) -> Profile:
    profile = session.profiles.get(profile_id)
    if profile is None:
        raise ProfileNotFoundError("Profile not found.")
    return profile


@router.get("/avatars", summary="List the avatars")
def list_avatars(client: _ClientDep) -> list[str]:
    """Names of the free avatars, then those the add-ons add."""
    return client.families.avatars()


@router.get("/avatars/pro", summary="List the Pro avatars")
def list_premium_avatars(client: _ClientDep) -> list[str]:
    """Names of the avatars the add-ons add."""
    return client.families.premium_avatars()


@router.get("/avatars/locked", summary="List the avatars the plan leaves out")
def list_locked_avatars(client: _ClientDep) -> list[str]:
    """Names of the avatars that need Pro."""
    return client.families.locked_avatars()


@router.get("/profiles", summary="List profiles")
def list_profiles(signed_in: _SignedInDep, include_archived: bool = False) -> list[_Profile]:
    """Return the profiles, oldest first."""
    session = signed_in.session
    profiles = session.profiles.list(include_archived=include_archived)
    return [_answer(session, profile) for profile in profiles]


@router.post("/profiles", summary="Add a profile", status_code=status.HTTP_201_CREATED)
def create_profile(body: _ProfileCreate, signed_in: _SignedInDep) -> _ProfileAdded:
    """Add a profile. Its temporary password is in the answer, only this once."""
    session = signed_in.session
    profile = session.profiles.create(
        body.name,
        body.type,
        date_of_birth=body.date_of_birth,
        tax_region=body.tax_region,
        avatar=body.avatar,
    )
    password = session.profiles.reset_password(profile.id)
    answer = _answer(session, profile)
    return _ProfileAdded(**answer.model_dump(), temporary_password=password)


@router.post("/profiles/{profile_id}/reset-password", summary="Give a new temporary password")
def reset_password(
    profile_id: str, signed_in: _SignedInDep, registry: _RegistryDep
) -> _TemporaryPassword:
    """Replace a member's password and log out their sessions."""
    session = signed_in.session
    password = session.profiles.reset_password(profile_id)
    registry._close_profile(session.family.id, _find(session, profile_id).id)
    return _TemporaryPassword(temporary_password=password)


@router.get("/profiles/due-for-adulthood", summary="Juniors who are now adults")
def due_for_adulthood(signed_in: _SignedInDep, on: date | None = None) -> list[_Profile]:
    """Juniors aged 18 or over on a date (today by default), to offer conversion."""
    session = signed_in.session
    return [_answer(session, profile) for profile in session.profiles.due_for_adulthood(on)]


@router.get("/profiles/availability", summary="Which profile types can be added")
def profile_availability(signed_in: _SignedInDep) -> _ProfileRoom:
    """Lets a screen show the plan limit before asking for any details."""
    profiles = signed_in.session.profiles
    return _ProfileRoom(
        adult=profiles.has_free_slot("adult"), junior=profiles.has_free_slot("junior")
    )


@router.get("/profiles/{profile_id}", summary="Get a profile")
def get_profile(profile_id: str, signed_in: _SignedInDep) -> _Profile:
    """Return one profile."""
    return _answer(signed_in.session, _find(signed_in.session, profile_id))


@router.patch("/profiles/{profile_id}", summary="Change a profile")
def update_profile(profile_id: str, body: _ProfileUpdate, signed_in: _SignedInDep) -> _Profile:
    """Change only the fields that are sent."""
    session = signed_in.session
    changes = body.model_dump(exclude_unset=True)
    return _answer(session, session.profiles.update(profile_id, **changes))


@router.delete(
    "/profiles/{profile_id}",
    summary="Delete an archived profile permanently",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_profile(
    profile_id: str,
    signed_in: _SignedInDep,
    registry: _RegistryDep,
    transfer_accounts_to: str | None = None,
    delete_accounts: bool = False,
) -> None:
    """Erase an archived profile for good and log out its sessions.

    A profile with accounts needs one of the two choices for them.
    """
    session = signed_in.session
    found = _find(session, profile_id)
    session.profiles.remove(
        found.id, transfer_accounts_to=transfer_accounts_to, delete_accounts=delete_accounts
    )
    registry._close_profile(session.family.id, found.id)


@router.post("/profiles/{profile_id}/archive", summary="Archive a profile")
def archive_profile(
    profile_id: str,
    signed_in: _SignedInDep,
    registry: _RegistryDep,
    body: _Password | None = None,
) -> _Profile:
    """An archived profile does not count against the limit and cannot sign in.

    The admin may archive another profile, and an adult their own, which needs their password
    and logs them out.
    """
    session = signed_in.session
    password = body.password.get_secret_value() if body else None
    profile = session.profiles.archive(profile_id, password)
    # Before closing: an adult's own session is one of those closed.
    answer = _answer(session, profile)
    registry._close_profile(session.family.id, profile.id)
    return answer


@router.post("/profiles/{profile_id}/unarchive", summary="Restore an archived profile")
def unarchive_profile(
    profile_id: str, signed_in: _SignedInDep, registry: _RegistryDep
) -> _ProfileRestored:
    """Bring a profile back, when there is a free slot, with a new temporary password."""
    session = signed_in.session
    profile, password = session.profiles.unarchive(profile_id)
    if password:
        registry._close_profile(session.family.id, profile.id)
    answer = _answer(session, profile)
    return _ProfileRestored(**answer.model_dump(), temporary_password=password)


@router.post("/profiles/{profile_id}/convert-to-adult", summary="Make a junior an adult")
def convert_to_adult(profile_id: str, signed_in: _SignedInDep) -> _Profile:
    """Convert a junior who is 18 or over."""
    session = signed_in.session
    return _answer(session, session.profiles.convert_to_adult(profile_id))


@router.get("/profiles/{profile_id}/age", summary="Age on a date")
def age(profile_id: str, on: date, signed_in: _SignedInDep) -> _Age:
    """Return the age on a stated date, or null without a date of birth."""
    return _Age(age=_find(signed_in.session, profile_id).age_on(on))
