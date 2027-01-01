"""What route handlers ask for: the client, the sessions and the signed-in family."""

from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, HTTPException, Security, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from penzo import Client
from penzo.families import FamilySession

from penzo_api._state import _get_client, _get_registry, _SessionRegistry

_bearer = HTTPBearer(auto_error=False, description="The token returned when logging in.")

_ClientDep = Annotated[Client, Depends(_get_client)]
_RegistryDep = Annotated[_SessionRegistry, Depends(_get_registry)]


@dataclass(frozen=True)
class _SignedIn:
    token: str
    session: FamilySession


def _signed_in(
    registry: _RegistryDep,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Security(_bearer)],
) -> _SignedIn:
    """Return the logged in family of the request's token, or raise 401."""
    session = None if credentials is None else registry._get(credentials.credentials)
    if credentials is None or session is None or session.logged_out:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            detail="Log in to a family first.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return _SignedIn(credentials.credentials, session)


_SignedInDep = Annotated[_SignedIn, Depends(_signed_in)]
