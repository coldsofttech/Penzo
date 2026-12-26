"""Device pairing for ``--qr``: a code for this run, exchanged for a cookie."""

from __future__ import annotations

import hashlib
import hmac
import secrets

_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"  # no look-alikes such as O and 0
_LENGTH = 8
_MAX_DEVICES = 50
_COOKIE = "__Host-penzo_pair"

_PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pair this device</title></head>
<body>
<h1>Pair this device</h1>
<p>{message}</p>
<form method="get" action="/pair">
<input name="code" required maxlength="16" autocomplete="off" autocapitalize="characters"
 aria-label="Pairing code">
<button type="submit">Pair</button>
</form>
</body></html>
"""


def _page(message: str = "Enter the pairing code shown on the computer running Penzo.") -> bytes:
    """Return the pairing page. ``message`` is always one of Penzo's own texts."""
    return _PAGE.format(message=message).encode()


def _digest(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


class _Pairing:
    """The run's pairing code and the devices that have used it."""

    def __init__(self) -> None:
        self._code = "".join(secrets.choice(_ALPHABET) for _ in range(_LENGTH))
        self._devices: dict[str, None] = {}

    def _redeem(self, code: str) -> str | None:
        """Return a ``Set-Cookie`` value for the right code, otherwise ``None``."""
        if not hmac.compare_digest(code.strip().upper().encode(), self._code.encode()):
            return None
        token = secrets.token_urlsafe(32)
        while len(self._devices) >= _MAX_DEVICES:
            del self._devices[next(iter(self._devices))]
        self._devices[_digest(token)] = None
        # Lax, so the cookie is sent after following the link from a camera app.
        return f"{_COOKIE}={token}; Path=/; Secure; HttpOnly; SameSite=Lax"

    def _paired(self, cookie_header: str) -> bool:
        for part in cookie_header.split(";"):
            name, _, value = part.strip().partition("=")
            if name == _COOKIE:
                return _digest(value) in self._devices
        return False
