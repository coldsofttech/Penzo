from __future__ import annotations

__all__: list[str] = []

_RAW_BYTES = 20  # 160 bits: 32 base32 characters, shown as 8 groups of 4.
_GROUP = 4


def _new_recovery_key() -> str:
    """Return a new random recovery key, grouped so it can be written down."""
    import base64
    import os

    text = base64.b32encode(os.urandom(_RAW_BYTES)).decode("ascii")
    return "-".join(text[start : start + _GROUP] for start in range(0, len(text), _GROUP))


def _parse_recovery_key(recovery_key: object) -> bytes | None:
    """Return the key's bytes, ignoring case, spaces and dashes, or None when malformed."""
    import base64
    import binascii

    if not isinstance(recovery_key, str) or len(recovery_key) > 100:
        return None
    text = "".join(recovery_key.split()).replace("-", "").upper()
    try:
        raw = base64.b32decode(text)
    except (binascii.Error, ValueError):
        return None
    return raw if len(raw) == _RAW_BYTES else None


def _derive_from_recovery(raw: bytes, salt: bytes) -> bytes:
    """Derive the wrapping key with HKDF; the input is random, so no slow hash is needed."""
    from cryptography.hazmat.primitives.hashes import SHA256
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF

    return HKDF(algorithm=SHA256(), length=32, salt=salt, info=b"penzo-recovery").derive(raw)
