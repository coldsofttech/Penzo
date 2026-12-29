"""The desktop app's paths and identity, from the files in ``_config``."""

from pathlib import Path
from typing import Any

from penzo_desktop import __version__
from penzo_desktop._config._loader import _load_config

_PACKAGE_DIR = Path(__file__).parent
_CONFIG = _load_config()
_DEMO = _load_config("demo.penzo.toml")
_PREFERENCES = _load_config("preferences.penzo.toml")
_REMOTE = _load_config("remote.penzo.toml")
_WIDGETS = _load_config("widgets.penzo.toml")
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
_CERT_DAYS: int = _REMOTE["certificate_days"]
_CERT_RENEW_DAYS: int = _REMOTE["certificate_renew_days"]
_FORWARDER: dict[str, Any] = _REMOTE["forwarder"]
_GATEWAY: dict[str, Any] = _REMOTE["gateway"]
_PAIRING: dict[str, Any] = _REMOTE["pairing"]
_THROTTLE: dict[str, Any] = _REMOTE["throttle"]
_TUNNELS: dict[str, Any] = _REMOTE["tunnels"]
_DEMO_MONTHS: int = _DEMO["months"]
_DEMO_FILE: str = _DEMO["data_file"]
_DEMO_PREFIX: str = _DEMO["folder_prefix"]
_DEMO_DATA_DIR_VARIABLE: str = _DEMO["data_dir_variable"]
_TABLES: dict[str, Any] = _PREFERENCES["tables"]
_WINDOW_SIZE: tuple[int, int] = (_CONFIG["window"]["width"], _CONFIG["window"]["height"])
