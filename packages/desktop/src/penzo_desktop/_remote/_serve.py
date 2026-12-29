"""Run Penzo for other devices. Like the rest of the package, it never prints or exits."""

from __future__ import annotations

from contextlib import contextmanager
from typing import TYPE_CHECKING

from penzo_desktop._errors import _UiUnavailableError

if TYPE_CHECKING:
    from collections.abc import Callable, Generator


def _lan_address() -> str:
    """Return this computer's address on the local network."""
    import socket

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
        try:
            probe.connect(("192.0.2.1", 9))  # picks the outgoing interface; nothing is sent
        except OSError as exc:
            raise _UiUnavailableError("No network connection was found.") from exc
        return str(probe.getsockname()[0])


@contextmanager
def _lan(target: int, port: int, note: Callable[[str], None]) -> Generator[str]:
    from penzo_desktop._preferences import _preferences_file
    from penzo_desktop._remote._certs import _certificate, _fingerprint
    from penzo_desktop._remote._forwarder import _Forwarder

    address = _lan_address()
    cert, key = _certificate(_preferences_file().parent, address)
    forwarder = _Forwarder(address, port, target, cert, key)
    try:
        forwarder._start()
    except OSError as exc:
        raise _UiUnavailableError(f"Port {port} cannot be used. Choose one with --port.") from exc
    note(
        "Your browser will warn about the certificate. Before you continue, check that its\n"
        f"SHA-256 fingerprint is:\n{_fingerprint(cert)}\n"
        "If Windows asks, allow access on private networks only."
    )
    try:
        yield f"https://{address}:{port}"
    finally:
        forwarder._stop()


@contextmanager
def _tunnel(mode: str, target: int) -> Generator[str]:
    from penzo_desktop._remote import _tunnels

    start = _tunnels._tailscale if mode == "tailscale" else _tunnels._cloudflared
    url, process = start(target)
    try:
        yield url
    finally:
        _tunnels._stop_process(process)


def _share_note(url: str, code: str) -> str:
    """Return the QR code and pairing code to show for ``--qr``."""
    import io

    import segno

    drawing = io.StringIO()
    segno.make(f"{url}/pair?code={code}").terminal(out=drawing, compact=True)
    return f"{drawing.getvalue()}\nScan the code, or open {url} and enter: {code}"


def _run_remote(
    mode: str,
    *,
    port: int,
    qr: bool,
    on_ready: Callable[[str], None],
    note: Callable[[str], None],
) -> None:
    """Serve ``lan``, ``tailscale`` or ``cloudflared`` until stopped.

    Args:
        mode: How other devices reach this computer.
        port: The network port of ``lan``.
        qr: Require each device to pair with a QR code or pairing code.
        on_ready: Called once with a JSON line holding the address to open.
        note: Called with messages for the person running Penzo.

    Raises:
        _UiUnavailableError: If the server, the network or the tunnel tool cannot be used.
    """
    import json
    from contextlib import ExitStack
    from urllib.parse import urlsplit

    from cornea import AppFactory
    from penzo_api import logout_all

    from penzo_desktop._app import _build_shell
    from penzo_desktop._remote._gateway import _Gateway
    from penzo_desktop._remote._pairing import _Pairing

    shell = _build_shell(window=False, shared=True)
    pairing = _Pairing() if qr else None
    shell.app.add_middleware(_Gateway, allowed_hosts=shell.app.state.allowed_hosts, pairing=pairing)
    with ExitStack() as stack:

        def share(ready: object) -> None:
            exposed = _lan(shell.port, port, note) if mode == "lan" else _tunnel(mode, shell.port)
            url = stack.enter_context(exposed)
            AppFactory.allow_host(shell.app, urlsplit(url).netloc)
            if pairing is not None:
                note(_share_note(url, pairing._code))
            if mode == "cloudflared":
                warning = "Anyone on the internet with this address can reach Penzo"
                note(f"{warning}{' but needs the pairing code.' if qr else '. Consider --qr.'}")
            note("Press Ctrl+C to stop.")
            on_ready(json.dumps({"event": "ready", "mode": mode, "url": url}))

        try:
            shell.run(on_ready=share)
        finally:
            logout_all()
