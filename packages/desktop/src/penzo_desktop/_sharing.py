"""The running app, as the Remote add-on shares it: a second server beside the window's."""

from __future__ import annotations

from typing import TYPE_CHECKING

from penzo_desktop._actions import _ACTIONS

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable
    from pathlib import Path
    from typing import Any


class _SharedServer:
    """A window-less Cornea shell, serving on this computer only."""

    def __init__(self, shell: Any) -> None:
        self._shell = shell

    @property
    def port(self) -> int:
        return int(self._shell.port)

    def allow_host(self, host: str) -> None:
        from cornea import AppFactory

        AppFactory.allow_host(self._shell.app, host)

    def stop(self) -> None:
        self._shell.stop()


class _DesktopHost:
    """Penzo's desktop app as a ``penzo.addons._helpers.SharingHost``."""

    def __init__(self) -> None:
        self._closers: list[Callable[[], None]] = []

    def on_close(self, callback: Callable[[], None]) -> None:
        if callback not in self._closers:
            self._closers.append(callback)

    def _close(self) -> None:
        """Tell the add-on the app is closing."""
        for close in self._closers:
            close()

    def serve(self, gateway: Callable[..., Any]) -> _SharedServer:
        from penzo_desktop._app import _build_shell

        shell = _build_shell(window=False, shared=True)
        shell.app.add_middleware(gateway, allowed_hosts=shell.app.state.allowed_hosts)
        shell.start()
        return _SharedServer(shell)

    def refused(self, path: str) -> bool:
        """Whether ``path`` controls the window, an action Penzo did not add, or sharing."""
        if path == "/api/window" or path.startswith("/api/window/"):
            return True
        if path.startswith("/api/v1/addons/actions/remote."):
            return True
        prefix = "/api/bridge/"
        return path.startswith(prefix) and path.removeprefix(prefix) not in _ACTIONS

    def body_limit(self, path: str) -> int | None:
        from penzo_api import MAX_UPLOAD_BYTES, is_upload

        return MAX_UPLOAD_BYTES if is_upload(path) else None

    def data_folder(self) -> Path:
        from penzo_desktop._preferences import _preferences_file

        return _preferences_file().parent

    def end_sessions(self, tokens: Iterable[str]) -> None:
        from penzo_api import end_session

        for token in tokens:
            end_session(token)
