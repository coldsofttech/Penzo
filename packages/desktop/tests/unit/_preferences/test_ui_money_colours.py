"""The money colours each profile chooses."""

import pytest

from penzo_desktop._actions import _get_money_colours, _set_money_colours

_DEFAULTS = {"in": "green", "out": "grey", "transfer": "blue"}


def test_each_profile_keeps_its_own_colours() -> None:
    chosen = {"in": "blue", "out": "red", "transfer": "purple"}

    _set_money_colours(chosen, "p1")

    assert _get_money_colours("p1") == chosen
    assert _get_money_colours("p2") == _DEFAULTS
    assert _get_money_colours() == _DEFAULTS


@pytest.mark.parametrize(
    "colours",
    [{"in": "green"}, {**_DEFAULTS, "out": "url(x)"}, {**_DEFAULTS, "net": "red"}, ["green"]],
)
def test_unknown_colours_are_refused(colours: dict[str, str]) -> None:
    with pytest.raises(ValueError, match="Unknown money colour"):
        _set_money_colours(colours, "p1")
