"""Start ``tailscale serve`` or a ``cloudflared`` quick tunnel to the local server."""

from __future__ import annotations

from typing import TYPE_CHECKING

from penzo_desktop._errors import _UiUnavailableError

if TYPE_CHECKING:
    import subprocess


def _program(name: str) -> str:
    import shutil

    path = shutil.which(name)
    if path is None:
        raise _UiUnavailableError(f"'{name}' was not found. Install it and try again.")
    return path


def _stop_process(process: subprocess.Popen[str]) -> None:
    import subprocess

    process.terminate()
    try:
        process.wait(5)
    except subprocess.TimeoutExpired:
        process.kill()


def _cloudflared(port: int) -> tuple[str, subprocess.Popen[str]]:
    """Open a quick tunnel and return its public address and process."""
    import queue
    import re
    import subprocess
    import threading

    from penzo_desktop._settings import _TUNNELS

    command = [_program("cloudflared"), "tunnel", "--no-autoupdate"]
    process = subprocess.Popen(  # noqa: S603
        [*command, "--url", f"http://127.0.0.1:{port}"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    found: queue.Queue[str | None] = queue.Queue()

    def read() -> None:
        # Keeps draining after the address is found, so cloudflared never blocks on a full pipe.
        for line in process.stderr or ():
            if match := re.search(_TUNNELS["quick_url_pattern"], line):
                found.put(match.group())
        found.put(None)

    threading.Thread(target=read, daemon=True).start()
    try:
        url = found.get(timeout=_TUNNELS["timeout_seconds"])
    except queue.Empty:
        url = None
    if url is None:
        _stop_process(process)
        raise _UiUnavailableError("cloudflared did not give an address. Check your connection.")
    return url, process


def _tailscale(port: int) -> tuple[str, subprocess.Popen[str]]:
    """Serve the port on the tailnet over HTTPS and return the address and process."""
    import json
    import subprocess

    from penzo_desktop._settings import _TUNNELS

    program = _program("tailscale")
    try:
        status = json.loads(
            subprocess.run(  # noqa: S603
                [program, "status", "--json"],
                capture_output=True,
                check=True,
                encoding="utf-8",
                timeout=_TUNNELS["timeout_seconds"],
            ).stdout
        )
        name = status["Self"]["DNSName"].rstrip(".")
        running = status["BackendState"] == "Running"
        certificates = status.get("CertDomains")
    except (subprocess.SubprocessError, ValueError, KeyError) as exc:
        raise _UiUnavailableError("Tailscale did not report its status. Is it running?") from exc
    if not running or not name:
        raise _UiUnavailableError("Sign in to Tailscale on this computer and try again.")
    if not certificates:
        # Without them 'tailscale serve' waits and nothing answers on the address.
        raise _UiUnavailableError(
            "HTTPS is off for your tailnet. Enable 'HTTPS Certificates' at "
            "https://login.tailscale.com/admin/dns and try again."
        )
    # Its messages go to stderr, so the user sees what to do if HTTPS is not switched on.
    process = subprocess.Popen(  # noqa: S603
        [program, "serve", f"http://127.0.0.1:{port}"], stdout=2, text=True
    )
    try:
        process.wait(2)
    except subprocess.TimeoutExpired:
        return f"https://{name}", process
    raise _UiUnavailableError("'tailscale serve' stopped. See its message above.")
