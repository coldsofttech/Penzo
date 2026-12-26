from __future__ import annotations

from enum import Enum
from typing import TYPE_CHECKING

from ._errors import MoneyError

if TYPE_CHECKING:
    from ._money import Money


class Direction(Enum):
    """
    Sign convention: money out is negative, in is positive,
    as seen from the account; zero is NONE.
    """

    IN = "in"
    OUT = "out"
    NONE = "none"


def direction_of(money: Money) -> Direction:
    """Determine direction based on money amount."""
    if money.minor_units > 0:
        return Direction.IN
    elif money.minor_units < 0:
        return Direction.OUT
    else:
        return Direction.NONE


def outflow(money: Money) -> Money:
    """Convert unsigned magnitude to outflow (negative)."""
    if money.minor_units < 0:
        raise MoneyError("magnitude must not be negative")
    return -money


def inflow(money: Money) -> Money:
    """Convert unsigned magnitude to inflow (positive)."""
    if money.minor_units < 0:
        raise MoneyError("magnitude must not be negative")
    return money


def to_account_sign(money: Money, *, inverted: bool) -> Money:
    """Convert a bank-style amount to the account convention; negate it when ``inverted``."""
    if inverted:
        return -money
    return money
