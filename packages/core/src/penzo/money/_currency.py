from __future__ import annotations

import json
import pathlib
from functools import cache
from typing import TYPE_CHECKING

from ._errors import MoneyError

if TYPE_CHECKING:
    from collections.abc import Mapping


def _exponent(code: str) -> int:
    """Return the minor-unit exponent for a currency code."""
    if not isinstance(code, str):
        raise MoneyError("Currency code must be a string", [code])

    if len(code) != 3:
        raise MoneyError("Currency code must be exactly 3 characters", [code])

    if not code.isascii() or not code.isupper():
        raise MoneyError("Currency code must be uppercase ASCII letters", [code])

    try:
        return _load()[code]
    except KeyError:
        raise MoneyError(f"Unknown currency code: {code!r}", [code]) from None


@cache
def _load() -> Mapping[str, int]:
    """Load currency data once."""
    path = pathlib.Path(__file__).parent / "_currencies.json"
    with path.open(encoding="utf-8") as f:
        data: dict[str, int] = json.load(f)
    return data


__all__ = ["_exponent"]
