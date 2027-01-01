"""One redacted JSON object per log record."""

from __future__ import annotations

import json
import logging
from contextvars import ContextVar
from typing import TYPE_CHECKING

from ._redact import _redact

if TYPE_CHECKING:
    from types import TracebackType

__all__: list[str] = []

# Set by whatever serves a request, so that its lines can be told apart.
request_id_var: ContextVar[str] = ContextVar("penzo_request_id", default="-")


def _where(trace: TracebackType | None) -> list[str]:
    """Return the places an error passed through, without any values."""
    import traceback
    from pathlib import Path

    return [
        f"{Path(frame.filename).name}:{frame.lineno} in {frame.name}"
        for frame in traceback.extract_tb(trace)
    ]


def _errors(error: BaseException | None) -> list[dict[str, object]]:
    """Describe an error and its causes by type and place. Messages can hold data."""
    found: list[dict[str, object]] = []
    seen: set[int] = set()
    while error is not None and id(error) not in seen:
        seen.add(id(error))
        found.append({"type": type(error).__name__, "at": _where(error.__traceback__)})
        error = error.__cause__ or (None if error.__suppress_context__ else error.__context__)
    return found


class JsonFormatter(logging.Formatter):
    """Format log records as one redacted JSON object per line."""

    def format(self, record: logging.LogRecord) -> str:
        """Return the line for a record."""
        payload: dict[str, object] = {
            "time": self.formatTime(record),
            "level": record.levelname,
            "logger": record.name,
            "message": _redact(record.getMessage()),
            "request_id": _redact(request_id_var.get()),
        }
        if record.exc_info:
            payload["errors"] = _errors(record.exc_info[1])
        return json.dumps(payload)
