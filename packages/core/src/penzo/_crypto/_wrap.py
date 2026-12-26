from __future__ import annotations

__all__: list[str] = []

_NONCE_BYTES = 12


def _wrap(wrapping_key: bytes, data_key: bytes | bytearray, context: str) -> bytes:
    """Encrypt the data key with AES-256-GCM.

    ``context`` names the family and the kind of wrap, so a wrap cannot be moved to another.
    """
    import os

    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    nonce = os.urandom(_NONCE_BYTES)
    sealed = AESGCM(wrapping_key).encrypt(nonce, bytes(data_key), context.encode("utf-8"))
    return nonce + sealed


def _unwrap(wrapping_key: bytes, wrapped: bytes, context: str) -> bytearray | None:
    """Return the data key, or None when the key, context or stored bytes are wrong."""
    from cryptography.exceptions import InvalidTag
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    nonce, sealed = wrapped[:_NONCE_BYTES], wrapped[_NONCE_BYTES:]
    try:
        return bytearray(AESGCM(wrapping_key).decrypt(nonce, sealed, context.encode("utf-8")))
    except (InvalidTag, ValueError):
        return None
