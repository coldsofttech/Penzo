"""Checking the further conditions and actions of a rule, which arrive untrusted."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Callable

__all__: list[str] = []

_MOST_WORDS = 20
_LONGEST = 100


def _refuse() -> Exception:
    from penzo.categories import CategoryError

    return CategoryError("That rule has a condition or action Penzo cannot read.")


def _word(value: object) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > _LONGEST:
        raise _refuse()
    return value.strip()


def _words(value: object) -> list[str]:
    if not isinstance(value, list) or len(value) > _MOST_WORDS:
        raise _refuse()
    return [_word(each) for each in value]


def _number(low: int, high: int) -> Callable[[object], int]:
    def check(value: object) -> int:
        if type(value) is not int or not low <= value <= high:
            raise _refuse()
        return value

    return check


def _weekdays(value: object) -> list[int]:
    if not isinstance(value, list) or len(value) > 7:
        raise _refuse()
    day = _number(0, 6)
    return sorted({day(each) for each in value})


def _date(value: object) -> str:
    from datetime import date

    try:
        return date.fromisoformat(_word(value)).isoformat()
    except ValueError:
        raise _refuse() from None


def _direction(value: object) -> str:
    if value not in ("in", "out"):
        raise _refuse()
    return str(value)


def _flag(value: object) -> bool:
    if not isinstance(value, bool):
        raise _refuse()
    return value


def _checked(given: object, checks: dict[str, Callable[[object], Any]]) -> dict[str, Any] | None:
    """Return the entries that are set, each checked. Unknown ones are refused."""
    if given is None:
        return None
    if not isinstance(given, dict) or set(given) - set(checks):
        raise _refuse()
    found = {
        key: checks[key](value)
        for key, value in given.items()
        if value not in (None, "", [], False)
    }
    return found or None


def _conditions_of(given: object) -> dict[str, Any] | None:
    return _checked(
        given,
        {
            "excluded": _words,
            "direction": _direction,
            "account_type": _word,
            "owner_id": _word,
            "currency": _word,
            "day_from": _number(1, 31),
            "day_to": _number(1, 31),
            "weekdays": _weekdays,
            "date_from": _date,
            "date_to": _date,
            "merchant_type": _word,
            "current_category_id": _word,
        },
    )


def _actions_of(given: object) -> dict[str, Any] | None:
    actions = _checked(given, {"merchant": _word, "transfer_account_id": _word, "review": _flag})
    if actions and len(actions.get("merchant", "")) > 60:
        raise _refuse()
    return actions
