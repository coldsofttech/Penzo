"""What an app offers an add-on that shares it with other devices."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Protocol

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable
    from pathlib import Path


class SharedServer(Protocol):
    """A second server of the running app, on this computer only."""

    @property
    def port(self) -> int:
        """The port it listens on."""
        ...

    def allow_host(self, host: str) -> None:
        """Accept requests addressed to ``host``, for example ``192.168.1.2:8765``."""
        ...

    def stop(self) -> None:
        """Stop serving. Safe to call more than once."""
        ...


class SharingHost(Protocol):
    """The app that can be shared, such as Penzo's desktop app."""

    def serve(self, gateway: Callable[..., Any]) -> SharedServer:
        """Start a server whose every request goes through ``gateway`` first.

        ``gateway`` is an ASGI middleware factory, called with the app and ``allowed_hosts``.
        """
        ...

    def refused(self, path: str) -> bool:
        """Say whether ``path`` is only for the computer running the app."""
        ...

    def body_limit(self, path: str) -> int | None:
        """Return the largest request body ``path`` takes, ``None`` for the usual limit."""
        ...

    def on_close(self, callback: Callable[[], None]) -> None:
        """Call ``callback`` when the app closes. Adding the same one again has no effect."""
        ...

    def data_folder(self) -> Path:
        """Return where the add-on may keep its own files."""
        ...

    def end_sessions(self, tokens: Iterable[str]) -> None:
        """Sign out the sessions with these tokens."""
        ...


_hosts: list[SharingHost] = []


def set_sharing_host(host: SharingHost | None) -> None:
    """Say which app can be shared, ``None`` when it no longer can."""
    _hosts.clear()
    if host is not None:
        _hosts.append(host)


def sharing_host() -> SharingHost | None:
    """Return the app that can be shared, ``None`` outside one."""
    return _hosts[0] if _hosts else None
