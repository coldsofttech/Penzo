"""The missing months each account's notice was closed for."""

import pytest

from penzo_desktop._actions import _ACTIONS

_get = _ACTIONS["get_closed_months"]
_set = _ACTIONS["set_closed_months"]


def test_each_account_keeps_its_own_months() -> None:
    _set("a1", ["2026-11"])

    assert _get("a1") == ["2026-11"]
    assert _get("a2") == []


@pytest.mark.parametrize(
    ("account", "months"),
    [("", ["2026-11"]), ("a" * 65, []), ("a1", ["2026-13"]), ("a1", "2026-11")],
)
def test_unusable_values_are_refused(account: str, months: list[str]) -> None:
    with pytest.raises(ValueError, match="Unknown"):
        _set(account, months)
