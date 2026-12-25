from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path


__all__: list[str] = []


class _Host:
    """Penzo's host object passed to add-ons.

    Satisfies the LicensingSource protocol.
    """

    def __init__(self, settings_path: Path) -> None:
        self._settings_path = settings_path

    @property
    def settings_path(self) -> Path:
        """The JSON file that stores settings, including the licence text."""
        return self._settings_path

    def revoked_license_ids(self) -> frozenset[str]:
        """Return the licence ids the product has revoked."""
        return frozenset()

    def features_enabled(self) -> bool:
        """Return ``False`` when the product has turned paid features off."""
        return True

    def trusted_now(self) -> datetime | None:
        """Return a timezone-aware time the user cannot wind back, or ``None`` to use local time."""
        return None


def _host_for(database: str | None) -> _Host | None:
    """Create a host for the given database path, or None if in-memory.

    Args:
        database: The path to the database file, or None for no host.

    Returns:
        A host object, or None if the database is in-memory.
    """
    if not database or database == ":memory:":
        return None
    from pathlib import Path

    return _Host(Path(database).with_name("settings.json"))
