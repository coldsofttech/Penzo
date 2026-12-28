"""The colours each profile chose for money in, money out and transfers."""

from __future__ import annotations

from penzo_desktop._preferences import _read, _save

_SWATCHES = ("green", "red", "blue", "purple", "orange", "grey")
_DEFAULTS = {"in": "green", "out": "grey", "transfer": "blue"}


def _read_money_colours(profile: str | None = None) -> dict[str, str]:
    """Return the profile's colours, with the default for any not usable."""
    saved = _read("money_colours", profile)
    chosen = saved if isinstance(saved, dict) else {}
    return {
        kind: chosen[kind] if chosen.get(kind) in _SWATCHES else default
        for kind, default in _DEFAULTS.items()
    }


def _save_money_colours(colours: dict[str, str], profile: str | None = None) -> None:
    """Save the colour of each kind of money.

    Raises:
        ValueError: If a kind, a colour or the profile is not usable.
    """
    if (
        not isinstance(colours, dict)
        or colours.keys() != _DEFAULTS.keys()
        or any(colour not in _SWATCHES for colour in colours.values())
    ):
        raise ValueError("Unknown money colour")
    _save("money_colours", colours, profile)
