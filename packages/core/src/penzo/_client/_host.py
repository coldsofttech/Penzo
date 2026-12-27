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

    def trusted_now(self) -> datetime:
        """Return the current UTC time from this computer's clock.

        Never ``None``: the licensing runtime rejects every license when a source gives no time.
        """
        from datetime import UTC, datetime

        return datetime.now(UTC)


def _host_for(folder: Path) -> _Host:
    """Create the host for a data folder, whose settings file sits inside it."""
    return _Host(folder / "settings.json")
