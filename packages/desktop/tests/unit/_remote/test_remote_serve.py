import socket
import ssl
import threading
from pathlib import Path

import pytest

from penzo_desktop import __main__ as ui_main
from penzo_desktop._errors import _UiUnavailableError
from penzo_desktop._remote import _serve, _tunnels
from penzo_desktop._remote._certs import _certificate, _fingerprint
from penzo_desktop._remote._forwarder import _Forwarder


def test_certificate_is_kept_until_the_address_changes(tmp_path: Path) -> None:
    cert, key = _certificate(tmp_path, "127.0.0.1")
    first = _fingerprint(cert)

    assert key.is_file()
    assert _fingerprint(_certificate(tmp_path, "127.0.0.1")[0]) == first
    assert _fingerprint(_certificate(tmp_path, "192.168.1.5")[0]) != first


def test_forwarder_carries_bytes_over_tls(tmp_path: Path) -> None:
    cert, key = _certificate(tmp_path, "127.0.0.1")
    with socket.create_server(("127.0.0.1", 0)) as inner:

        def echo() -> None:
            connection, _ = inner.accept()
            with connection:
                connection.sendall(connection.recv(100))

        threading.Thread(target=echo, daemon=True).start()
        forwarder = _Forwarder("127.0.0.1", 0, inner.getsockname()[1], cert, key)
        forwarder._start()
        try:
            context = ssl.create_default_context(cafile=str(cert))
            context.minimum_version = ssl.TLSVersion.TLSv1_2
            with (
                socket.create_connection(("127.0.0.1", forwarder._port), timeout=5) as raw,
                context.wrap_socket(raw, server_hostname="127.0.0.1") as device,
            ):
                device.sendall(b"hello")
                assert device.recv(100) == b"hello"
        finally:
            forwarder._stop()


def test_missing_tool_is_a_clear_error(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("shutil.which", lambda _: None)

    with pytest.raises(_UiUnavailableError, match="cloudflared"):
        _tunnels._cloudflared(1)


@pytest.mark.parametrize(
    ("argv", "expected"),
    [
        (["--mode", "lan"], {"port": 8765, "qr": False}),
        (["--mode", "lan", "--port", "9000", "--qr"], {"port": 9000, "qr": True}),
        (["--mode", "cloudflared", "--browser"], {"port": 8765, "qr": False}),
    ],
)
def test_network_modes_are_passed_on(
    monkeypatch: pytest.MonkeyPatch, argv: list[str], expected: dict[str, object]
) -> None:
    calls: list[dict[str, object]] = []
    monkeypatch.setattr(_serve, "_run_remote", lambda mode, **options: calls.append(options))

    assert ui_main.main(argv) == 0
    assert {name: calls[0][name] for name in expected} == expected


@pytest.mark.parametrize(
    "argv",
    [
        ["--qr"],
        ["--port", "9000"],
        ["--mode", "tailscale", "--port", "9000"],
        ["--mode", "lan", "--port", "0"],
        ["--mode", "lan", "--dev"],
    ],
)
def test_options_that_do_not_fit_are_refused(argv: list[str]) -> None:
    with pytest.raises(SystemExit) as exit_info:
        ui_main.main(argv)

    assert exit_info.value.code == 2
