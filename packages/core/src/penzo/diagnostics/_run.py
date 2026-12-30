"""Collect the diagnostics report."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import os

    from ._models import Diagnostics

__all__ = ["run"]

# Where the WebView2 runtime records its version, for everyone or for one user.
_WEBVIEW2_KEY = r"Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"


def run(path: str | os.PathLike[str] | None = None) -> Diagnostics:
    """Check this installation and describe it.

    Args:
        path: Optional data folder. If not provided, uses the default
            per-user data folder.

    Returns:
        The report. It holds no financial or personal data.
    """
    import platform
    from pathlib import Path

    from penzo import __version__
    from penzo._client._host import _host_for
    from penzo._db._paths import _default_data_dir
    from penzo.licensing import Licensing

    from ._checks import _check_database, _check_folder
    from ._models import Diagnostics

    folder = Path(path).absolute() if path is not None else _default_data_dir()
    found = Licensing(_host_for(folder)).status()
    database, schema = _check_database(folder / "penzo.db")
    return Diagnostics(
        penzo_version=__version__,
        python_version=platform.python_version(),
        system=platform.platform(),
        webview2_version=_webview2_version(),
        schema_version=schema,
        plan=found.type if found.active and found.type else "free",
        license_status=found.status,
        addons=tuple(feature.name for feature in found.features),
        checks=(_check_folder(folder), database),
    )


def _webview2_version() -> str | None:
    import sys

    if sys.platform != "win32":
        return None
    import winreg

    places = (
        (winreg.HKEY_LOCAL_MACHINE, rf"SOFTWARE\WOW6432Node\{_WEBVIEW2_KEY}"),
        (winreg.HKEY_LOCAL_MACHINE, rf"SOFTWARE\{_WEBVIEW2_KEY}"),
        (winreg.HKEY_CURRENT_USER, rf"Software\{_WEBVIEW2_KEY}"),
    )
    for hive, key in places:
        try:
            with winreg.OpenKey(hive, key) as opened:
                return str(winreg.QueryValueEx(opened, "pv")[0])
        except OSError:
            continue
    return None
