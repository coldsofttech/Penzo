"""The colours each profile chose for money in, money out and transfers."""

from __future__ import annotations

from ._window import _read, _save


def _read_money_colours(profile: str | None = None) -> dict[str, str]:
    """Return the profile's colours, with the default for any not usable."""
    from penzo_desktop._settings import _PREFERENCES

    swatches, defaults = (_PREFERENCES["money_colours"][key] for key in ("swatches", "defaults"))
    saved = _read("money_colours", profile)
    chosen = saved if isinstance(saved, dict) else {}
    return {
        kind: chosen[kind] if chosen.get(kind) in swatches else default
        for kind, default in defaults.items()
    }


def _save_money_colours(colours: dict[str, str], profile: str | None = None) -> None:
    """Save the colour of each kind of money.

    Raises:
        ValueError: If a kind, a colour or the profile is not usable.
    """
    from penzo_desktop._settings import _PREFERENCES

    swatches, defaults = (_PREFERENCES["money_colours"][key] for key in ("swatches", "defaults"))
    if (
        not isinstance(colours, dict)
        or colours.keys() != defaults.keys()
        or any(colour not in swatches for colour in colours.values())
    ):
        raise ValueError("Unknown money colour")
    _save("money_colours", colours, profile)
