"""What a request from another device may reach, checked before Cornea and the API see it."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING
from urllib.parse import parse_qs

from penzo_desktop._actions import _ACTIONS
from penzo_desktop._remote._pairing import _page
from penzo_desktop._remote._throttle import _Throttle

if TYPE_CHECKING:
    from typing import Any

    from penzo_desktop._remote._pairing import _Pairing

_MAX_BODY = 1_048_576
_GUESSABLE = (
    "/api/v1/families/login",
    "/api/v1/families/recover",
    "/api/v1/families/recovery-key/check",
)
_PAGE_HEADERS = (
    (b"content-type", b"text/html; charset=utf-8"),
    (b"cache-control", b"no-store"),
    (b"referrer-policy", b"no-referrer"),
    (b"content-security-policy", b"default-src 'none'; form-action 'self'"),
    (b"x-content-type-options", b"nosniff"),
)


def _headers(scope: Any) -> dict[str, str]:
    return {k.decode("latin-1"): v.decode("latin-1") for k, v in scope.get("headers", ())}


async def _respond(send: Any, status: int, body: bytes, headers: Any) -> None:
    length = (b"content-length", str(len(body)).encode())
    await send({"type": "http.response.start", "status": status, "headers": [length, *headers]})
    await send({"type": "http.response.body", "body": body})


async def _refuse(send: Any, status: int, message: str) -> None:
    body = json.dumps({"detail": message}).encode()
    await _respond(send, status, body, [(b"content-type", b"application/json")])


def _limit(path: str) -> int:
    """The largest body for a path. Only statement uploads carry a whole file."""
    from penzo_api.security import MAX_UPLOAD_BYTES, _is_upload

    return MAX_UPLOAD_BYTES if _is_upload(path) else _MAX_BODY


def _window_or_unknown_action(path: str) -> bool:
    """Whether the path controls this computer's window or calls an action Penzo did not add."""
    if path == "/api/window" or path.startswith("/api/window/"):
        return True
    prefix = "/api/bridge/"
    return path.startswith(prefix) and path.removeprefix(prefix) not in _ACTIONS


class _Gateway:
    """ASGI middleware for the network modes."""

    def __init__(self, app: Any, *, allowed_hosts: set[str], pairing: _Pairing | None) -> None:
        self.app = app
        self._hosts = allowed_hosts
        self._pairing = pairing
        self._throttle = _Throttle()

    async def __call__(self, scope: Any, receive: Any, send: Any) -> None:
        if scope["type"] == "lifespan":
            await self.app(scope, receive, send)
            return
        if scope["type"] != "http":
            await send({"type": "websocket.close", "code": 1008})  # Penzo uses no websockets
            return
        headers = _headers(scope)
        path = scope["path"]
        length = headers.get("content-length", "0")
        if headers.get("host", "").lower() not in self._hosts:
            await _refuse(send, 403, "Unexpected Host")
        elif "transfer-encoding" in headers or not length.isdigit() or int(length) > _limit(path):
            await _refuse(send, 413, "Request too large")
        elif _window_or_unknown_action(path):
            await _refuse(send, 403, "Only available on the computer running Penzo")
        elif self._pairing is not None and path == "/pair":
            await self._pair(scope, send)
        elif self._pairing is not None and not self._pairing._paired(headers.get("cookie", "")):
            if scope["method"] == "GET" and not path.startswith("/api/"):
                await _respond(send, 303, b"", [(b"location", b"/pair")])
            else:
                await _refuse(send, 401, "This device is not paired")
        elif scope["method"] == "POST" and path.rstrip("/") in _GUESSABLE:
            await self._guess(scope, receive, send)
        else:
            await self.app(scope, receive, send)

    async def _pair(self, scope: Any, send: Any) -> None:
        assert self._pairing is not None  # noqa: S101
        code = parse_qs(scope.get("query_string", b"").decode("latin-1")).get("code", [""])[0]
        if not code:
            await _respond(send, 200, _page(), _PAGE_HEADERS)
            return
        if self._throttle._blocked():
            await _respond(send, 429, _page("Too many tries. Wait a few minutes."), _PAGE_HEADERS)
            return
        cookie = self._pairing._redeem(code)
        if cookie is None:
            self._throttle._failed()
            await _respond(send, 403, _page("That code is not right."), _PAGE_HEADERS)
            return
        headers = [(b"location", b"/"), (b"set-cookie", cookie.encode("latin-1"))]
        await _respond(send, 303, b"", headers)

    async def _guess(self, scope: Any, receive: Any, send: Any) -> None:
        """Pass on a password or recovery key attempt, counting the ones that fail."""
        if self._throttle._blocked():
            await _refuse(send, 429, "Too many failed attempts. Wait a few minutes.")
            return
        status = 0
        body = bytearray()

        async def watch(message: Any) -> None:
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
            else:
                body.extend(message.get("body", b""))
            await send(message)

        await self.app(scope, receive, watch)
        # A wrong recovery key is a 200 that says it is not valid.
        if status >= 400 or b'"valid":false' in body:
            self._throttle._failed()
