from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path
    from typing import Any

    from penzo._client._host import _Host

    from ._models import LicenseInfo, LicenseRequest

__all__ = ["Licensing"]

# Licences are a few kilobytes. Anything far larger is not one.
_MAX_TOKEN_LENGTH = 64 * 1024


class Licensing:
    """The licence of this computer, shared by every family on it."""

    def __init__(self, host: _Host) -> None:
        """Create the interface.

        Args:
            host: What Penzo passes its add-ons.
        """
        self._host = host

    def status(self) -> LicenseInfo:
        """Return what the installed licence is worth now."""
        from ._addons import _licensed_addons
        from ._expiry import _with_expiry

        return _with_expiry(_info(_licensed_addons(self._host)), self._notice_path())

    def dismiss_notice(self) -> LicenseInfo:
        """Close the expiry notice until the next threshold is reached."""
        from ._expiry import _dismiss

        _dismiss(self.status(), self._notice_path())
        return self.status()

    def plans(self) -> dict[str, Any]:
        """Return the Free limits, and how much built-in content Free and Pro have.

        ``content`` maps each kind to its ``free`` and ``pro`` counts. ``pro`` is ``None``
        when it is not known without the add-ons or a licence.
        """
        from ._plans import _plan_comparison

        return _plan_comparison(self._host)

    def set(self, token: str) -> LicenseInfo:
        """Install a licence, replacing the current one.

        Args:
            token: The licence key, or the text of a licence file.

        Raises:
            NoAddonsError: If no add-on that takes a licence is installed.
            LicenseError: If it unlocks none of them on this computer. Nothing is installed.
        """
        import logging

        from ._errors import LicenseError

        text = token.strip()
        if not text or len(text) > _MAX_TOKEN_LENGTH:
            raise LicenseError("That is not a licence key.")
        licences = self._required()
        failures: list[Exception] = []
        for each in licences:
            try:
                each.install(text)
            except Exception as exc:
                failures.append(exc)
        if len(failures) == len(licences):
            raise LicenseError(_reason(failures[0])) from failures[0]
        logging.getLogger(__name__).info("Licence installed")
        return self.status()

    def remove(self) -> LicenseInfo:
        """Remove the installed licence.

        Raises:
            NoAddonsError: If no add-on that takes a licence is installed.
        """
        import logging

        for each in self._required():
            each.remove()
        logging.getLogger(__name__).info("Licence removed")
        return self.status()

    def request(self, license_type: str) -> LicenseRequest:
        """Return this computer's ID and how to ask for a licence. Nothing is sent.

        Args:
            license_type: ``"trial"`` or ``"pro"``.

        Raises:
            LicenseError: If the type is unknown.
        """
        from penzo._config import _LICENSING_FILE, _load_table

        from ._device import _device_hash
        from ._errors import LicenseError
        from ._models import LicenseRequest

        types = _load_table(_LICENSING_FILE, "types")
        if license_type not in types:
            raise LicenseError(f"The licence type must be one of: {', '.join(types)}.")
        device_id = _device_hash()
        name = types[license_type]
        return LicenseRequest(
            type=license_type,
            device_id=device_id,
            email=_load_table(_LICENSING_FILE, "contact")["email"],
            subject=f"Penzo {name} licence request",
            message=f"Please issue a Penzo {name} licence for my device.\n\nDevice ID: {device_id}",
        )

    def _notice_path(self) -> Path:
        # Beside the settings file, which holds the licence and is left to the add-ons.
        return self._host.settings_path.with_name("license_notice.json")

    def _required(self) -> list[Any]:
        from ._addons import _licensed_addons
        from ._errors import NoAddonsError

        licences = _licensed_addons(self._host)
        if not licences:
            raise NoAddonsError("No add-ons are installed.")
        return licences


def _reason(error: Exception) -> str:
    """Return the add-on's explanation of a refused licence, and nothing of any other error."""
    if type(error).__name__.endswith("LicenseError"):
        return str(error)
    import logging

    logging.getLogger(__name__).warning("Installing a licence failed: %s", type(error).__name__)
    return "The licence could not be installed."


def _info(licences: list[Any]) -> LicenseInfo:
    """Summarise what the licence is worth to the installed add-ons. It never raises."""
    from ._models import LicensedFeature, LicenseInfo

    features = []
    checked = None
    for each in licences:
        try:
            unlocked = bool(each.allowed())
            feature = LicensedFeature(each.kit.spec.id, each.kit.spec.label, unlocked)
            found = each.check()
        except Exception:  # noqa: S112 - a broken add-on unlocks nothing
            continue
        features.append(feature)
        # One licence is shared, so prefer what an add-on it unlocks says about it.
        if found.kind is not None and (checked is None or unlocked):
            checked = found
    active = any(feature.unlocked for feature in features)
    if checked is None:
        return LicenseInfo(bool(licences), active, features=tuple(features))
    return LicenseInfo(
        addons_installed=True,
        active=active,
        type="trial" if checked.kind == "trial" else "pro",
        status=checked.status.value,
        detail=checked.detail,
        expires=checked.valid_until,
        features=tuple(features),
    )
