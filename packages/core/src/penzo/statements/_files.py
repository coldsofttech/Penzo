"""Encrypted files. Each is a format mark, a nonce and AES-256-GCM ciphertext.

The file name is authenticated too, so one file cannot be passed off as another.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

__all__: list[str] = []

_MARK = b"PZS1"
_NONCE_BYTES = 12
_PARTIAL = ".tmp"


def _cipher(key: bytes | bytearray) -> AESGCM:
    """A key for statement files only, derived from the family's data key."""
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.hashes import SHA256
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF

    if len(key) != 32:
        raise RuntimeError("The family is logged out.")
    derive = HKDF(algorithm=SHA256(), length=32, salt=None, info=b"penzo.statements.file")
    return AESGCM(derive.derive(bytes(key)))


def _write(folder: Path, key: bytes | bytearray, data: bytes) -> str:
    """Encrypt ``data`` to a new file with a random name, and return the name.

    Only encrypted bytes reach the disk, and a half-written file never has the final name.
    """
    import os
    import secrets

    from penzo._db._files import _create_private_folder

    name, nonce = secrets.token_hex(16), secrets.token_bytes(_NONCE_BYTES)
    sealed = _MARK + nonce + _cipher(key).encrypt(nonce, data, name.encode())
    _create_private_folder(folder)
    partial = folder / f"{name}{_PARTIAL}"
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0)
    try:
        with os.fdopen(os.open(partial, flags, 0o600), "wb") as file:
            file.write(sealed)
        os.replace(partial, folder / name)
    finally:
        _remove(folder, partial.name)
    return name


def _read(folder: Path, key: bytes | bytearray, name: str) -> bytes | None:
    """Return the decrypted bytes of a file, or None if it is missing or was changed."""
    from cryptography.exceptions import InvalidTag

    start = len(_MARK) + _NONCE_BYTES  # where the ciphertext begins
    try:
        sealed = (folder / name).read_bytes()
        if not sealed.startswith(_MARK):
            return None
        return _cipher(key).decrypt(sealed[len(_MARK) : start], sealed[start:], name.encode())
    except (OSError, InvalidTag, ValueError):
        return None


def _remove(folder: Path, name: str) -> None:
    """Delete a file if it can be. One left behind is unreadable without the key."""
    import contextlib

    with contextlib.suppress(OSError):
        (folder / name).unlink(missing_ok=True)
