from __future__ import annotations

__all__: list[str] = []

# No 0/O, 1/l/I, so a password read off the screen is typed correctly.
_ALPHABET = "abcdefghjkmnpqrstuvwxyz23456789"
_GROUPS = 4
_GROUP = 4


def _new_temporary_password() -> str:
    """Return a random password of about 79 bits, grouped so it can be typed."""
    import secrets

    return "-".join(
        "".join(secrets.choice(_ALPHABET) for _ in range(_GROUP)) for _ in range(_GROUPS)
    )
