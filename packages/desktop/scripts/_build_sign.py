"""Authenticode signing, used only when a certificate is given."""

from __future__ import annotations

from typing import TYPE_CHECKING

import _build_paths as paths

if TYPE_CHECKING:
    from pathlib import Path


def _find_signtool() -> str:
    import os
    import shutil
    from pathlib import Path

    found = shutil.which("signtool")
    if found:
        return found
    kits = Path(os.environ.get("PROGRAMFILES(X86)", "")) / "Windows Kits" / "10" / "bin"
    candidates = sorted(kits.glob("*/x64/signtool.exe"), reverse=True)
    if not candidates:
        raise SystemExit("signtool not found. Install the Windows SDK.")
    return str(candidates[0])


def _signing_flags() -> dict[str, str]:
    """The NSIS defines that make setup sign its uninstaller, empty without a certificate."""
    import os
    import sys

    if not os.environ.get("SIGN_PFX"):
        return {}
    # NSIS runs this file on the uninstaller; the certificate and password stay in the environment.
    return {"SIGN_PYTHON": sys.executable, "SIGN_SCRIPT": __file__}


def _sign(*files: Path) -> None:
    """Sign the files when ``SIGN_PFX`` and ``SIGN_PASSWORD`` are set, else leave them unsigned."""
    import os
    import subprocess

    pfx = os.environ.get("SIGN_PFX")
    if not pfx:
        print("SIGN_PFX not set: leaving the Windows files unsigned.")
        return
    password = os.environ["SIGN_PASSWORD"]
    timestamp = os.environ.get("SIGN_TIMESTAMP_URL", "http://timestamp.digicert.com")
    signtool = _find_signtool()
    for file in files:
        try:
            paths._run(
                signtool, "sign", "/fd", "SHA256", "/f", pfx, "/p", password,
                "/tr", timestamp, "/td", "SHA256", file,
            )  # fmt: skip
        except subprocess.CalledProcessError as error:
            # The error would print the whole command, password included.
            raise SystemExit(f"Signing {file.name} failed ({error.returncode}).") from None
        if os.environ.get("SIGN_TRUSTED"):  # a self-signed certificate fails this check
            paths._run(signtool, "verify", "/pa", "/v", file)


if __name__ == "__main__":
    import sys
    from pathlib import Path

    _sign(*(Path(name) for name in sys.argv[1:]))
