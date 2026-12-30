"""The Penzo client and the logged in families this process holds, all in memory."""

from __future__ import annotations

import hashlib
import secrets
import threading
from collections import OrderedDict
from contextlib import asynccontextmanager
from functools import lru_cache
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import AsyncIterator

    from fastapi import FastAPI
    from penzo import Client
    from penzo.families import FamilySession

_MAX_SESSIONS = 16


def _key(token: str) -> str:
    """Return the registry key of a token; the raw token is never stored."""
    return hashlib.sha256(token.encode()).hexdigest()


class _SessionRegistry:
    """One logged in family per token. The oldest is logged out when there are too many."""

    def __init__(self) -> None:
        self._sessions: OrderedDict[str, FamilySession] = OrderedDict()
        self._lock = threading.Lock()

    def _open(self, session: FamilySession) -> str:
        token = secrets.token_urlsafe(32)
        with self._lock:
            while len(self._sessions) >= _MAX_SESSIONS:
                self._sessions.popitem(last=False)[1].logout()
            self._sessions[_key(token)] = session
        return token

    def _get(self, token: str) -> FamilySession | None:
        with self._lock:
            return self._sessions.get(_key(token))

    def _close(self, token: str) -> None:
        with self._lock:
            session = self._sessions.pop(_key(token), None)
        if session is not None:
            session.logout()

    def _close_family(self, family_id: str, keep: str | None = None) -> None:
        """Log out a family's sessions, except the one reached by ``keep``."""
        spared = None if keep is None else _key(keep)
        with self._lock:
            for key, session in list(self._sessions.items()):
                if session.family.id == family_id and key != spared:
                    self._sessions.pop(key).logout()

    def _close_profile(self, family_id: str, profile_id: str, keep: str | None = None) -> None:
        """Log out a profile's sessions, except the one reached by ``keep``."""
        spared = None if keep is None else _key(keep)
        with self._lock:
            for key, session in list(self._sessions.items()):
                of_profile = session.family.id == family_id and session.profile_id == profile_id
                if of_profile and key != spared:
                    self._sessions.pop(key).logout()

    def _close_all(self) -> None:
        with self._lock:
            while self._sessions:
                self._sessions.popitem()[1].logout()


@lru_cache
def _get_client() -> Client:
    """Return the Penzo client, opened on first use."""
    import penzo

    from penzo_api.config import get_settings

    return penzo.client(get_settings().data_dir)


@lru_cache
def _get_registry() -> _SessionRegistry:
    return _SessionRegistry()


def logout_all() -> None:
    """Log out every family and close the data folder. A later request opens it again."""
    if _get_registry.cache_info().currsize:
        _get_registry()._close_all()
    if _get_client.cache_info().currsize:
        _get_client().close()
    _get_registry.cache_clear()
    _get_client.cache_clear()


def end_session(token: str) -> None:
    """Sign out the session of ``token``, if there is one."""
    if _get_registry.cache_info().currsize:
        _get_registry()._close(token)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Log out everything when the server stops."""
    yield
    logout_all()
