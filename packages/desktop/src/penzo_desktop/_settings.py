"""The desktop app's paths and identity, from ``_config/app.desktop.toml``."""

from pathlib import Path

from penzo_desktop import __version__
from penzo_desktop._config._loader import _load_config

_PACKAGE_DIR = Path(__file__).parent
_CONFIG = _load_config()
_GENERAL = _CONFIG["general"]
_UI_DIR = _PACKAGE_DIR / _GENERAL["ui_dir"]
_DIST_PATH: str = _GENERAL["dist_dir"]
_DEV_HOST: str = _GENERAL["dev_host"]
_DEV_COMMAND: str = _GENERAL["dev_command"]
_APP_ID: str = _GENERAL["app_id"]
_TITLE: str = _GENERAL["title"]
_VERSION = __version__
_ICON = _PACKAGE_DIR / _DIST_PATH / _GENERAL["icon_file"]
_LOADING = _CONFIG["loading"]
_WINDOW_SIZE: tuple[int, int] = (_CONFIG["window"]["width"], _CONFIG["window"]["height"])
