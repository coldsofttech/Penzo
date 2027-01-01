"""The WebView2 bootstrapper that setup carries, downloaded from Microsoft at build time."""

from __future__ import annotations

from typing import TYPE_CHECKING

import _build_paths as paths

if TYPE_CHECKING:
    from pathlib import Path

# Microsoft's permanent link to the Evergreen Bootstrapper. The file changes with new releases,
# so its signature is checked instead of a fixed hash.
_URL = "https://go.microsoft.com/fwlink/p/?LinkId=2124703"

_VERIFY = (
    "$s = Get-AuthenticodeSignature -LiteralPath $env:PENZO_SIGNED_FILE; "
    "if ($s.Status -ne 'Valid' -or "
    "$s.SignerCertificate.Subject -notmatch '(^|, )O=Microsoft Corporation(,|$)') { exit 1 }"
)


def _verify(file: Path) -> None:
    """Stop the build unless ``file`` carries a valid Microsoft signature."""
    import os
    import subprocess

    # PowerShell 7's module path, inherited on CI, stops Windows PowerShell loading the cmdlet.
    env = {key: value for key, value in os.environ.items() if key.upper() != "PSMODULEPATH"}
    env["PENZO_SIGNED_FILE"] = str(file)
    try:
        paths._run(
            paths._tool("powershell"), "-NoProfile", "-NonInteractive", "-Command", _VERIFY,
            env=env,
        )  # fmt: skip
    except subprocess.CalledProcessError:
        file.unlink(missing_ok=True)
        raise SystemExit(f"{file.name} is not signed by Microsoft.") from None


def _fetch_webview2(folder: Path) -> Path:
    """Download the bootstrapper into ``folder``, check its signature and return it."""
    from urllib.request import urlopen

    folder.mkdir(parents=True, exist_ok=True)
    target = folder / "MicrosoftEdgeWebview2Setup.exe"
    with urlopen(_URL, timeout=60) as response:
        target.write_bytes(response.read())
    _verify(target)
    return target
