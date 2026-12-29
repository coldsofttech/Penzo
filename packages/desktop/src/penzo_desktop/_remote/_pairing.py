"""Device pairing for ``--qr``: a code for this run, exchanged for a cookie."""

from __future__ import annotations

import hashlib
import hmac
import secrets
from pathlib import Path

_TEMPLATE = Path(__file__).with_name("pairing.html.tmpl")


def _page(message: str = "Enter the pairing code shown on the computer running Penzo.") -> bytes:
    """Return the pairing page. ``message`` is always one of Penzo's own texts."""
    return _TEMPLATE.read_text(encoding="utf-8").format(message=message).encode()


def _digest(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


class _Pairing:
    """The run's pairing code and the devices that have used it."""

    def __init__(self) -> None:
        from penzo_desktop._settings import _PAIRING

        alphabet, length = _PAIRING["code_alphabet"], _PAIRING["code_length"]
        self._code = "".join(secrets.choice(alphabet) for _ in range(length))
        self._devices: dict[str, None] = {}

    def _redeem(self, code: str) -> str | None:
        """Return a ``Set-Cookie`` value for the right code, otherwise ``None``."""
        if not hmac.compare_digest(code.strip().upper().encode(), self._code.encode()):
            return None
        from penzo_desktop._settings import _PAIRING

        token = secrets.token_urlsafe(32)
        while len(self._devices) >= _PAIRING["max_devices"]:
            del self._devices[next(iter(self._devices))]
        self._devices[_digest(token)] = None
        # Lax, so the cookie is sent after following the link from a camera app.
        return f"{_PAIRING['cookie_name']}={token}; Path=/; Secure; HttpOnly; SameSite=Lax"

    def _paired(self, cookie_header: str) -> bool:
        from penzo_desktop._settings import _PAIRING

        for part in cookie_header.split(";"):
            name, _, value = part.strip().partition("=")
            if name == _PAIRING["cookie_name"]:
                return _digest(value) in self._devices
        return False
