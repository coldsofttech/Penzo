"""Wire Cornea Shell to ``penzo_api``. It holds no business logic.

Cornea serves the built frontend, gates every mounted router behind its session cookie and
registers the native actions. It never prints or exits; the entry point does both.
"""

import sys
from collections.abc import Callable
from typing import TYPE_CHECKING, Any

from penzo_api import create_export_router, create_router, logout_all

from penzo_desktop import _settings
from penzo_desktop._actions import _ACTIONS
from penzo_desktop._dev_server import _dev_server
from penzo_desktop._errors import _UiUnavailableError
from penzo_desktop._save_dialog import _choose_save_path

if TYPE_CHECKING:
    from cornea import Shell


def _build_shell(*, dev: bool = False, window: bool = True, shared: bool = False) -> "Shell":
    """Build the Cornea shell.

    Args:
        dev: Start Vite (``npm run dev``) and show it through Cornea for hot reload.
        window: Open a native window. ``False`` only serves, so a browser can be used.
        shared: Let any number of browsers in, for sharing with other devices. Cornea's one-browser
            session is off, so the profile sign-in (and pairing) protect the data.

    Raises:
        _UiUnavailableError: If the UI needs Windows, or Cornea is not installed.
    """
    if sys.platform != "win32":
        raise _UiUnavailableError("The UI needs Windows. The library and API work on every system.")
    try:
        from cornea import (
            DEV_CSP,
            App,
            Loading,
            Process,
            Security,
            Shell,
            Static,
            Window,
        )
    except ImportError as exc:
        raise _UiUnavailableError("The UI needs the 'cornea-shell' package.") from exc

    source: Any
    security = Security(public_paths=("/",)) if shared else Security()
    if dev:
        command, url = _dev_server()
        source = Process(command, url=url, cwd=_settings._UI_DIR, mode="proxy")
        security = Security(csp=DEV_CSP)
    else:
        source = Static(package="penzo_desktop", package_path=_settings._DIST_PATH)

    icon = _settings._ICON if _settings._ICON.is_file() else None
    shell = Shell(
        source,
        routers=[create_router(), create_export_router(_choose_save_path)],
        security=security,
        window=(
            # Downloads let the app save files; Windows asks where.
            Window(title=_settings._TITLE, size=_settings._WINDOW_SIZE, icon=icon, downloads=True)
            if window
            else None
        ),
        identity=App(id=_settings._APP_ID),
        loading=Loading(title=_settings._TITLE, **_settings._LOADING),
    )
    for name, action in _ACTIONS.items():
        shell.action(name)(action)
    return shell


def _run_ui(
    *, dev: bool = False, window: bool = True, on_ready: Callable[[str], None] | None = None
) -> None:
    """Build the shell and run it until the window closes (or, without a window, until stopped).

    Every family is logged out when it ends.

    Args:
        dev: See ``_build_shell``.
        window: See ``_build_shell``.
        on_ready: Called once with a JSON line holding the address, which carries the one-time
            start-up token. Use it to show the address when there is no window.

    Raises:
        _UiUnavailableError: If the UI needs Windows, or Cornea is not installed.
    """
    import logging

    from penzo.addons._helpers import set_guides_folder, set_sharing_host

    from ._sharing import _DesktopHost

    shell = _build_shell(dev=dev, window=window)
    logger = logging.getLogger(__name__)
    logger.info("Desktop app started")
    sharing = _DesktopHost()
    set_sharing_host(sharing)
    set_guides_folder(_settings._GUIDES_DIR)
    if window:
        from ._downloads import _hide_download_popup
        from ._window import _use_per_monitor_dpi

        _use_per_monitor_dpi()
        _hide_download_popup()
    try:
        if on_ready is None:
            shell.run()
            return
        from cornea import ready_line

        shell.run(on_ready=lambda ready: on_ready(ready_line(ready)))
    finally:
        logger.info("Desktop app closed")
        sharing._close()
        set_sharing_host(None)
        logout_all()
