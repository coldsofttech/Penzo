"""The configured limits for reading a statement file."""

from __future__ import annotations

from typing import Any

__all__: list[str] = []


def _settings() -> dict[str, Any]:
    """Return the limits and delimiters for reading a statement file."""
    from ..._config import _IMPORTERS_FILE, _load_table

    return _load_table(_IMPORTERS_FILE, "csv")
