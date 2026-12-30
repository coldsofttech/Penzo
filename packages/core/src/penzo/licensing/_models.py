from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import datetime

__all__ = ["LicenseInfo", "LicenseRequest", "LicensedFeature"]


@dataclass(frozen=True)
class LicensedFeature:
    """An installed add-on, and whether the licence unlocks it."""

    id: str
    name: str
    unlocked: bool


@dataclass(frozen=True)
class LicenseInfo:
    """What the installed licence is worth on this computer.

    Attributes:
        addons_installed: Whether any add-on that takes a licence is installed.
        active: Whether the licence unlocks at least one of them.
        type: ``"trial"`` or ``"pro"``, or None when there is no readable licence.
        status: The result of checking the licence, such as ``"ok"`` or ``"expired"``.
        detail: Why the licence does not work, when the check says.
        expires: When the licence ends, if it does.
        features: The installed add-ons.
        days_left: Whole days until it ends; 0 on the last day and after.
        notice: The expiry notice to show, as its threshold in days, or None.
    """

    addons_installed: bool
    active: bool = False
    type: str | None = None
    status: str | None = None
    detail: str = ""
    expires: datetime | None = None
    features: tuple[LicensedFeature, ...] = ()
    days_left: int | None = None
    notice: int | None = None


@dataclass(frozen=True)
class LicenseRequest:
    """What to send to ask for a licence. Nothing is sent by Penzo."""

    type: str
    device_id: str
    email: str
    subject: str
    message: str
