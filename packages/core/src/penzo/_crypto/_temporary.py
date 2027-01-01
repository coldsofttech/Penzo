from __future__ import annotations

from ._settings import _settings

__all__: list[str] = []


def _new_temporary_password() -> str:
    """Return a random password of about 79 bits, grouped so it can be typed."""
    import secrets

    settings = _settings()
    alphabet, size = settings["temporary_alphabet"], settings["temporary_group"]
    return "-".join(
        "".join(secrets.choice(alphabet) for _ in range(size))
        for _ in range(settings["temporary_groups"])
    )
