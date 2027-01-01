"""Baseline protections: response headers and a request size limit.

HTTPS itself, request timeouts and connection limits belong to the reverse proxy or load balancer.
Under Cornea its own middleware sets strict headers, so only the body limit is kept there.
"""

from collections.abc import Awaitable, Callable

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from starlette.types import ASGIApp

from penzo_api.errors import problem

# The interactive docs load scripts and styles, so a strict policy would break them.
DOCS_PREFIXES = ("/docs", "/redoc")
API_CSP = "default-src 'none'; frame-ancestors 'none'"
HSTS = "max-age=31536000; includeSubDomains"


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Add headers that stop browsers from guessing types, framing or caching API responses."""

    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        response = await call_next(request)
        headers = response.headers
        headers.setdefault("X-Content-Type-Options", "nosniff")
        headers.setdefault("X-Frame-Options", "DENY")
        headers.setdefault("Referrer-Policy", "no-referrer")
        path = request.url.path
        if not path.startswith(DOCS_PREFIXES):
            headers.setdefault("Content-Security-Policy", API_CSP)
        if path.startswith("/api/"):
            headers.setdefault("Cache-Control", "no-store")
        # Only meaningful over HTTPS. The scheme is correct behind a proxy that is trusted.
        if request.url.scheme == "https":
            headers.setdefault("Strict-Transport-Security", HSTS)
        return response


# A 10 MB file as base64, with room for the rest of the request.
MAX_UPLOAD_BYTES = 14_100_000
_UPLOADS = (
    "/importers/suggest",
    "/importers/read",
    "/importers/jobs/read",
    "/addons/actions/statements.sample-preview",
    "/addons/actions/statements.sample-save",
)


def is_upload(path: str) -> bool:
    return path.startswith("/api/") and path.endswith(_UPLOADS)


class BodyLimitMiddleware(BaseHTTPMiddleware):
    """Reject requests whose declared ``Content-Length`` is above the limit with ``413``.

    Chunked uploads have no declared length, so also set a body size limit at the proxy.
    Statement uploads carry a whole file, so their paths have their own limit.
    """

    def __init__(self, app: ASGIApp, max_bytes: int) -> None:
        super().__init__(app)
        self._max_bytes = max_bytes

    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        declared = request.headers.get("content-length", "")
        limit = self._max_bytes
        if is_upload(request.url.path):
            limit = max(limit, MAX_UPLOAD_BYTES)
        if declared.isdigit() and int(declared) > limit:
            return problem(413, f"Request body is larger than {limit} bytes.")
        return await call_next(request)
