"""The missing months each account's notice was closed for, on this computer."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ._window import _read_all, _save

if TYPE_CHECKING:
    from collections.abc import Callable
    from typing import Any

_NAME = "closed_months"
_ID_LIMIT = 64
_ACCOUNT_LIMIT = 500
_MONTH_LIMIT = 600


def _saved() -> dict[str, object]:
    found = _read_all().get(_NAME)
    return found if isinstance(found, dict) else {}


def _is_month(value: object) -> bool:
    import re

    return isinstance(value, str) and re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", value) is not None


def _get_closed_months(account: str) -> list[str]:
    """Return the months the account's notice was closed for."""
    months = _saved().get(account)
    return [m for m in months if _is_month(m)] if isinstance(months, list) else []


def _set_closed_months(account: str, months: list[str]) -> None:
    """Save the months closed for one account, forgetting the oldest account past the limit.

    Raises:
        ValueError: If the account or a month is not usable.
    """
    if not isinstance(account, str) or not 0 < len(account) <= _ID_LIMIT:
        raise ValueError("Unknown account")
    if (
        not isinstance(months, list)
        or len(months) > _MONTH_LIMIT
        or not all(_is_month(month) for month in months)
    ):
        raise ValueError("Unknown month")
    saved = _saved()
    saved.pop(account, None)
    kept = list(saved.items())[-(_ACCOUNT_LIMIT - 1) :]
    _save(_NAME, {**dict(kept), account: months}, None)


_CLOSED_MONTH_ACTIONS: dict[str, Callable[..., Any]] = {
    "get_closed_months": _get_closed_months,
    "set_closed_months": _set_closed_months,
}
