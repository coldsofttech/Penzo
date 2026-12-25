from __future__ import annotations

__all__: list[str] = []

_N = 2**14
_R = 8
_P = 1
_SALT_BYTES = 16
_KEY_BYTES = 32


def _hash_password(password: str) -> str:
    """Hash a password using scrypt.

    Args:
        password: The password to hash.

    Returns:
        A string representation of the hashed password in the format
        'scrypt$<n>$<r>$<p>$<salt_b64>$<hash_b64>'.
    """
    import base64
    import hashlib
    import os

    from ._validate import _nfc

    salt = os.urandom(_SALT_BYTES)
    key = hashlib.scrypt(
        password=_nfc(password).encode("utf-8"),
        salt=salt,
        n=_N,
        r=_R,
        p=_P,
        dklen=_KEY_BYTES,
        maxmem=64 * 1024 * 1024,
    )
    return "scrypt${n}${r}${p}${salt_b64}${hash_b64}".format(
        n=_N,
        r=_R,
        p=_P,
        salt_b64=base64.urlsafe_b64encode(salt).decode("ascii"),
        hash_b64=base64.urlsafe_b64encode(key).decode("ascii"),
    )


def _verify_password(password: str, stored: str) -> bool:
    """Verify a password against its stored hash.

    Args:
        password: The password to verify.
        stored: The stored hash in the format 'scrypt$<n>$<r>$<p>$<salt_b64>$<hash_b64>'.

    Returns:
        True if the password matches the hash, False otherwise.
    """
    import base64
    import hashlib
    import hmac

    from ._validate import _nfc

    try:
        scheme, n_str, r_str, p_str, salt_b64, hash_b64 = stored.split("$")
    except ValueError:
        return False

    if scheme != "scrypt":
        return False

    try:
        n = int(n_str)
        r = int(r_str)
        p = int(p_str)
        salt = base64.urlsafe_b64decode(salt_b64.encode("ascii"))
        stored_key = base64.urlsafe_b64decode(hash_b64.encode("ascii"))
    except (ValueError, TypeError):
        return False

    try:
        key = hashlib.scrypt(
            password=_nfc(password).encode("utf-8"),
            salt=salt,
            n=n,
            r=r,
            p=p,
            dklen=len(stored_key),
            maxmem=64 * 1024 * 1024,
        )
    except Exception:
        return False

    return hmac.compare_digest(key, stored_key)
