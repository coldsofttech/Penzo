"""Where ``--dev`` runs Vite: on a free port, so it never clashes with another app's server."""

from penzo_desktop import _settings


def _dev_server() -> tuple[str, str]:
    """Return the command that starts Vite and the address it will serve on."""
    import socket

    host = _settings._DEV_HOST
    with socket.socket() as probe:
        probe.bind((host, 0))
        port = probe.getsockname()[1]
    # strictPort: fail rather than move to a port Cornea is not watching.
    command = f"{_settings._DEV_COMMAND} -- --host {host} --port {port} --strictPort"
    return command, f"http://{host}:{port}"
