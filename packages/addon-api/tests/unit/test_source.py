from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from penzo_addon_api._licensing import Licensing
from penzo_addon_api._source import LicensingSource

if TYPE_CHECKING:
    from datetime import datetime


def test_licensing_source_protocol_structure() -> None:
    """Test that LicensingSource has exactly the required members."""
    # Check that it's a Protocol
    assert getattr(LicensingSource, "_is_protocol", False) is True

    # Check required attributes exist in the protocol
    attrs = ["settings_path", "revoked_license_ids", "features_enabled", "trusted_now"]
    for attr in attrs:
        assert attr in LicensingSource.__dict__ or attr in getattr(
            LicensingSource, "__annotations__", {}
        )

    # Verify no extra attributes
    protocol_attrs = []
    if hasattr(LicensingSource, "__protocol_attrs__"):
        protocol_attrs = list(LicensingSource.__protocol_attrs__)
    else:
        # Fallback to checking the dict and annotations
        if "settings_path" in LicensingSource.__dict__ or "settings_path" in getattr(
            LicensingSource, "__annotations__", {}
        ):
            protocol_attrs.append("settings_path")
        if "revoked_license_ids" in LicensingSource.__dict__ or "revoked_license_ids" in getattr(
            LicensingSource, "__annotations__", {}
        ):
            protocol_attrs.append("revoked_license_ids")
        if "features_enabled" in LicensingSource.__dict__ or "features_enabled" in getattr(
            LicensingSource, "__annotations__", {}
        ):
            protocol_attrs.append("features_enabled")
        if "trusted_now" in LicensingSource.__dict__ or "trusted_now" in getattr(
            LicensingSource, "__annotations__", {}
        ):
            protocol_attrs.append("trusted_now")

    assert set(protocol_attrs) == set(attrs)


def test_licensing_source_can_be_used_with_licensing() -> None:
    """Test that a structural fake implementing LicensingSource works with Licensing."""

    class _FakeSource:
        settings_path = Path("fake-settings.json")

        def revoked_license_ids(self) -> frozenset[str]:
            return frozenset({"id1", "id2"})

        def features_enabled(self) -> bool:
            return False

        def trusted_now(self) -> datetime | None:
            return None

    licensing = Licensing(_FakeSource())

    assert licensing.revoked_license_ids() == frozenset({"id1", "id2"})
    assert licensing.enabled() is False
    assert licensing.trusted_now() is None


def test_licensing_source_instantiation_raises() -> None:
    """Test that attempting to instantiate LicensingSource directly raises TypeError."""
    with pytest.raises(TypeError, match="cannot be instantiated"):
        LicensingSource()  # type: ignore
