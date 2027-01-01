"""Redacted JSON logging to stderr and the log files, with a request ID on every line."""

import logging
import time
import uuid
from collections.abc import Awaitable, Callable
from pathlib import Path

from penzo.logs import start
from penzo.logs._helpers import JsonFormatter, request_id_var
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

__all__ = ["JsonFormatter", "RequestIdMiddleware", "configure_logging", "request_id_var"]

REQUEST_ID_HEADER = "X-Request-ID"
_logger = logging.getLogger(__name__)


def configure_logging(level: str, data_dir: Path | None = None) -> None:
    """Send all logs, including uvicorn's, to stderr and to the data folder's ``logs``."""
    from penzo._db._paths import _default_data_dir

    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers[:] = [handler]
    root.setLevel(level.upper())
    # Uvicorn writes whole addresses, with their searches and amounts. The middleware below
    # writes a line without them instead.
    logging.getLogger("uvicorn.access").disabled = True
    start(data_dir.absolute() if data_dir else _default_data_dir(), everything=True)


class RequestIdMiddleware(BaseHTTPMiddleware):
    """Reuse the caller's ``X-Request-ID`` or create one, and return it on the response."""

    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        request_id = request.headers.get(REQUEST_ID_HEADER) or uuid.uuid4().hex
        token = request_id_var.set(request_id)
        started = time.perf_counter()
        try:
            response = await call_next(request)
            # The route's pattern, never the address asked for.
            route = getattr(request.scope.get("route"), "path", "unmatched")
            _logger.info(
                "%s %s %d %dms",
                request.method,
                route,
                response.status_code,
                (time.perf_counter() - started) * 1000,
            )
        finally:
            request_id_var.reset(token)
        response.headers[REQUEST_ID_HEADER] = request_id
        return response
