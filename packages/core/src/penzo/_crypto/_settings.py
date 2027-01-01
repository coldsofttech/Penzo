"""The settings of the crypto modules."""

from __future__ import annotations

from typing import Any

__all__: list[str] = []


def _settings() -> dict[str, Any]:
    """Return the ``[crypto]`` table of the data file, read once."""
    from penzo._config import _SETTINGS_FILE, _load_table

    return _load_table(_SETTINGS_FILE, "crypto")
