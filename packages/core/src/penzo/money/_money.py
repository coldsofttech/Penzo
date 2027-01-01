from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from ._currency import _exponent
from ._currency_data import _load
from ._errors import MoneyError

if TYPE_CHECKING:
    from typing import Self


@dataclass(frozen=True, slots=True)
class Money:
    minor_units: int
    currency: str

    def __post_init__(self) -> None:
        if not isinstance(self.minor_units, int) or isinstance(self.minor_units, bool):
            raise MoneyError("minor_units must be an integer")
        _exponent(self.currency)

    @classmethod
    def from_string(cls, amount: str, currency: str) -> Self:
        """Return an amount written as a plain decimal, such as ``-12.50``, in a currency.

        Raises:
            MoneyError: If the amount or the currency code cannot be used.
        """
        if not isinstance(amount, str):
            raise MoneyError("amount must be a string")
        if not isinstance(currency, str):
            raise MoneyError("currency must be a string")

        exp = _exponent(currency)
        if "e" in amount.lower() or " " in amount:
            raise MoneyError("amount must not contain spaces or exponent notation")

        negative = amount.startswith("-")
        integer_part, separator, fractional_part = (amount[1:] if negative else amount).partition(
            "."
        )
        digits_ok = integer_part.isascii() and integer_part.isdecimal()
        if separator:
            digits_ok = digits_ok and fractional_part.isascii() and fractional_part.isdecimal()
        if not digits_ok:
            raise MoneyError("malformed amount string")
        if len(fractional_part) > exp:
            raise MoneyError(f"amount has more fractional digits than {currency} allows")

        try:
            minor_units = int(integer_part + fractional_part.ljust(exp, "0"))
        except ValueError:
            raise MoneyError("amount is too large") from None
        return cls(-minor_units if negative else minor_units, currency)

    def to_string(self) -> str:
        """Return the amount as a plain decimal with the currency's decimal places, no symbol."""
        exp = _exponent(self.currency)
        sign = "-" if self.minor_units < 0 else ""
        try:
            digits = str(abs(self.minor_units))
        except ValueError:
            raise MoneyError("amount is too large") from None
        if exp == 0:
            return sign + digits
        digits = digits.rjust(exp + 1, "0")
        return f"{sign}{digits[:-exp]}.{digits[-exp:]}"

    def format(self) -> str:
        """Return the amount for display, with the currency's symbol and default separators.

        ``to_string`` is the form to store or send; ``from_string`` does not read this one.
        """
        info = _load()[self.currency]
        whole, _, fraction = self.to_string().removeprefix("-").partition(".")
        size, others = info.get("digit_groups", (3, 3))
        groups: list[str] = []
        while len(whole) > size:
            groups.insert(0, whole[-size:])
            whole, size = whole[:-size], others
        groups.insert(0, whole)
        text = info["thousands_separator"].join(groups)
        if fraction:
            text += info["decimal_separator"] + fraction
        symbol = info["symbol"]
        # A symbol ending in a letter or full stop would run into the digits.
        gap = " " if symbol[-1].isalpha() or symbol[-1] == "." else ""
        text = f"{symbol}{gap}{text}"
        return f"-{text}" if self.minor_units < 0 else text

    def _check(self, other: object) -> tuple[int, int]:
        if not isinstance(other, Money):
            return NotImplemented, NotImplemented
        if self.currency != other.currency:
            raise MoneyError("currencies must match")
        return self.minor_units, other.minor_units

    def __add__(self, other: object) -> Self:
        lhs, rhs = self._check(other)
        if lhs is NotImplemented:
            return NotImplemented
        return self.__class__(lhs + rhs, self.currency)

    def __sub__(self, other: object) -> Self:
        lhs, rhs = self._check(other)
        if lhs is NotImplemented:
            return NotImplemented
        return self.__class__(lhs - rhs, self.currency)

    def __neg__(self) -> Self:
        return self.__class__(-self.minor_units, self.currency)

    def __lt__(self, other: object) -> bool:
        lhs, rhs = self._check(other)
        if lhs is NotImplemented:
            return NotImplemented
        return lhs < rhs

    def __le__(self, other: object) -> bool:
        lhs, rhs = self._check(other)
        if lhs is NotImplemented:
            return NotImplemented
        return lhs <= rhs

    def __gt__(self, other: object) -> bool:
        lhs, rhs = self._check(other)
        if lhs is NotImplemented:
            return NotImplemented
        return lhs > rhs

    def __ge__(self, other: object) -> bool:
        lhs, rhs = self._check(other)
        if lhs is NotImplemented:
            return NotImplemented
        return lhs >= rhs

    @property
    def exponent(self) -> int:
        """How many decimal places the currency has."""
        return _exponent(self.currency)
