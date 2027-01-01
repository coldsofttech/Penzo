"""Turns logging on for a data folder, and keeps the user's log settings."""

from __future__ import annotations

import logging
import threading
from typing import TYPE_CHECKING

from ._model import LogMode, LogSettings

if TYPE_CHECKING:
    from pathlib import Path

    from ._handler import _DailyFileHandler

__all__: list[str] = []

_SETTINGS_FILE = "log-settings.json"
_LEVELS = {
    LogMode.OFF: logging.CRITICAL + 1,
    LogMode.ERRORS: logging.ERROR,
    LogMode.NORMAL: logging.INFO,
    LogMode.DEBUG: logging.DEBUG,
}
# The loggers that follow the mode. Every other library is only heard from warnings up: some of
# them write what they are reading, such as the text of a statement, in their debug messages.
_OWN = ("penzo", "penzo_api", "penzo_desktop")
_LOCK = threading.RLock()
_active: _DailyFileHandler | None = None
# Whether an application asked for other libraries' warnings. Kept while no folder is logged to.
_everything = False


def _load(data_dir: Path) -> LogSettings:
    """Return the saved settings, or the defaults if there are none that can be read."""
    import json

    try:
        saved = json.loads((data_dir / _SETTINGS_FILE).read_text(encoding="utf-8"))
        return LogSettings(**saved)
    except (OSError, ValueError, TypeError):
        return LogSettings()


def _save(data_dir: Path, settings: LogSettings) -> None:
    """Save the settings, and apply them at once if this folder is being logged to."""
    import json
    from dataclasses import asdict

    from penzo._db._files import _create_private_file

    path = data_dir / _SETTINGS_FILE
    _create_private_file(path)
    path.write_text(json.dumps(asdict(settings)), encoding="utf-8")
    with _LOCK:
        if _active is not None and _active._folder == data_dir / "logs":
            _start(data_dir)


def _is_wanted(record: logging.LogRecord) -> bool:
    """Whether a record is Penzo's own, or a warning from another library."""
    return record.name.partition(".")[0] in _OWN or record.levelno >= logging.WARNING


def _start(data_dir: Path, *, everything: bool = False) -> None:
    """Write log records to ``data_dir/logs``, replacing any folder used before.

    Args:
        data_dir: The data folder.
        everything: Also write what other libraries warn about. For applications only: a program
            that uses Penzo as a library keeps its own logging.
    """
    global _active, _everything
    from ._format import JsonFormatter
    from ._handler import _DailyFileHandler

    with _LOCK:
        _everything = _everything or everything
        _stop()
        settings = _load(data_dir)
        handler = _DailyFileHandler(data_dir / "logs", settings)
        handler.setFormatter(JsonFormatter())
        level = _LEVELS[settings.mode]
        handler.setLevel(level)
        for name in _OWN:
            logging.getLogger(name).setLevel(level)
        if _everything:
            handler.addFilter(_is_wanted)
            logging.getLogger().addHandler(handler)
        else:
            for name in _OWN:
                logging.getLogger(name).addHandler(handler)
        _active = handler


def _stop() -> None:
    """Stop writing to the log folder."""
    global _active
    with _LOCK:
        if _active is None:
            return
        for name in ("", *_OWN):
            logging.getLogger(name).removeHandler(_active)
        _active.close()
        _active = None


def _release(data_dir: Path) -> None:
    """Stop writing to ``data_dir``, so that it can be moved or deleted."""
    with _LOCK:
        if _active is not None and _active._folder == data_dir / "logs":
            _stop()
