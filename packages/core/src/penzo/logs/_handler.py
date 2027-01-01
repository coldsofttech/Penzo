"""Writes the log files of a day, and deletes those that are too old or too many.

Files are only ever added to and never renamed, so several Penzo processes can share the folder
on every system.
"""

from __future__ import annotations

import logging
from datetime import date, timedelta
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path
    from typing import TextIO

    from ._model import LogSettings

__all__: list[str] = []

_PATTERN = "penzo-*.log"
# A day's log moves to a new file at this share of the space allowed for all of them.
_FILES_IN_LIMIT = 5


def _numbered(path: Path) -> tuple[str, int]:
    """Sort key of a log file: its day, then its number in that day."""
    day, _, number = path.stem.removeprefix("penzo-").partition(".")
    return day, int(number) if number.isdigit() else 0


class _DailyFileHandler(logging.Handler):
    """Append records to ``penzo-<day>.log``, keeping the folder within its limits."""

    def __init__(self, folder: Path, settings: LogSettings) -> None:
        super().__init__()
        self._folder = folder
        self._settings = settings
        self._stream: TextIO | None = None
        self._path: Path | None = None
        self._day = ""

    def _open(self, day: str) -> TextIO:
        from penzo._db._files import _create_private_file

        part = 0
        limit = self._settings.max_mb * 1024 * 1024 // _FILES_IN_LIMIT
        while True:
            path = self._folder / (f"penzo-{day}.{part}.log" if part else f"penzo-{day}.log")
            if not path.exists() or path.stat().st_size < limit:
                break
            part += 1
        _create_private_file(path)
        self._path, self._day = path, day
        return path.open("a", encoding="utf-8")

    def _prune(self) -> None:
        import contextlib

        oldest = (date.today() - timedelta(days=self._settings.keep_days - 1)).isoformat()
        room = self._settings.max_mb * 1024 * 1024
        # Newest first, so it is the oldest that no longer fit.
        for path in sorted(self._folder.glob(_PATTERN), key=_numbered, reverse=True):
            with contextlib.suppress(OSError):
                room -= path.stat().st_size
                if path != self._path and (room < 0 or _numbered(path)[0] < oldest):
                    path.unlink()

    def emit(self, record: logging.LogRecord) -> None:
        from penzo._db._files import _create_private_folder

        try:
            line = self.format(record) + "\n"
            day = date.today().isoformat()
            limit = self._settings.max_mb * 1024 * 1024 // _FILES_IN_LIMIT
            if self._stream is None or day != self._day or self._stream.tell() >= limit:
                _create_private_folder(self._folder)
                self._close_stream()
                self._stream = self._open(day)
                self._prune()
            self._stream.write(line)
            self._stream.flush()
        except Exception:
            self.handleError(record)

    def handleError(self, record: logging.LogRecord) -> None:
        """Drop the record. The default prints it unredacted."""

    def _close_stream(self) -> None:
        if self._stream is not None:
            self._stream.close()
            self._stream = None

    def close(self) -> None:
        self.acquire()
        try:
            self._close_stream()
        finally:
            self.release()
        super().close()
