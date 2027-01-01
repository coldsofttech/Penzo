"""Verifying and reading a feed manifest."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, NamedTuple

from ._errors import FeedError

if TYPE_CHECKING:
    from collections.abc import Mapping

__all__: list[str] = []

# Signed ahead of the manifest, so the key cannot vouch for any other kind of data.
_CONTEXT = b"penzo-feed-manifest\n"


class _Entry(NamedTuple):
    id: str
    name: str
    schema: int
    min_penzo: str
    sha256: str
    size: int


class _Manifest(NamedTuple):
    sequence: int
    profiles: tuple[_Entry, ...]
    release: str | None


def _version(text: str) -> tuple[int, ...]:
    """Return ``1.2.3`` as numbers to compare, ignoring any pre-release suffix."""
    import re

    found = re.match(r"\d+(?:\.\d+)*", text)
    if not found:
        raise FeedError("The feed has a version that cannot be read.")
    return tuple(int(part) for part in found.group().split("."))


def _digest(data: bytes) -> str:
    """Return a profile's checksum, the same whatever its line endings."""
    from hashlib import sha256

    return sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def _verify(manifest: bytes, signature: bytes, keys: Mapping[str, str]) -> None:
    """Check the manifest was signed by a trusted key.

    Raises:
        FeedError: If it was not.
    """
    import json
    from base64 import b64decode

    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

    try:
        signed = json.loads(signature)
        key = Ed25519PublicKey.from_public_bytes(b64decode(keys[signed["kid"]], validate=True))
        key.verify(b64decode(signed["signature"], validate=True), _CONTEXT + manifest)
    except (InvalidSignature, ValueError, KeyError, TypeError) as exc:
        raise FeedError("The feed's signature is not valid.") from exc


def _entry(row: Mapping[str, Any], max_bytes: int) -> _Entry:
    import re

    entry = _Entry(**row)
    texts = (entry.id, entry.name, entry.min_penzo, entry.sha256)
    if not all(isinstance(text, str) for text in texts):
        raise TypeError("text expected")
    # The ID becomes a file path, so nothing else is allowed in it.
    if not re.fullmatch(r"[a-z]{2}/[a-z0-9_]{1,40}", entry.id):
        raise ValueError("bad profile ID")
    if not (isinstance(entry.schema, int) and isinstance(entry.size, int)):
        raise TypeError("number expected")
    if not 0 < entry.size <= max_bytes:
        raise ValueError("bad size")
    return entry


def _read(
    manifest: bytes, signature: bytes, keys: Mapping[str, str], limits: Mapping[str, Any]
) -> _Manifest:
    """Verify a manifest, then read it.

    Raises:
        FeedError: If the signature is wrong or the manifest is not understood.
    """
    import json
    import re

    _verify(manifest, signature, keys)
    try:
        data = json.loads(manifest)
        if data["feed"] != limits["version"]:
            raise FeedError("This version of Penzo cannot read the feed. Update Penzo.")
        rows = data["profiles"]
        if len(rows) > limits["max_profiles"]:
            raise ValueError("too many profiles")
        profiles = tuple(_entry(row, limits["profile_max_bytes"]) for row in rows)
        sequence, release = data["sequence"], data["release"]
        if not isinstance(sequence, int):
            raise TypeError("number expected")
        if release is not None and not re.fullmatch(r"\d+\.\d+\.\d+", release):
            raise ValueError("bad release")
    except (ValueError, KeyError, TypeError) as exc:
        raise FeedError("The feed's manifest is not valid.") from exc
    return _Manifest(sequence, profiles, release)
