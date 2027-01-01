"""Make the key pair that signs the feed.

Usage, from the repository root::

    python packages/core/scripts/feed/keygen.py KEY_ID PRIVATE_KEY_FILE

The private key is written to the file and never printed. Keep a safe copy outside the repository.
"""

from __future__ import annotations

import argparse
import os
from base64 import b64encode
from pathlib import Path


def generate(kid: str, private_file: Path) -> str:
    """Write a new private key and return the line that trusts its public key."""
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    key = Ed25519PrivateKey.generate()
    # Never overwrites, and only the owner can read it where the system supports that.
    handle = os.open(private_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(handle, "wb") as file:
        file.write(b64encode(key.private_bytes_raw()))
    public = b64encode(key.public_key().public_bytes_raw()).decode()
    return f'"{kid}" = "{public}"'


def _main() -> None:
    parser = argparse.ArgumentParser(description="Make the feed's signing key.")
    parser.add_argument("kid", help="a name for the key, such as feed-2026")
    parser.add_argument("private_file", type=Path)
    args = parser.parse_args()
    line = generate(args.kid, args.private_file)
    print(f"Add this under [keys] in feed.penzo.toml:\n{line}")


if __name__ == "__main__":
    _main()
