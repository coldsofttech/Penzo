"""The amounts, fee and rate of a transfer between currencies.

The rate is never stored: it follows from the two amounts and the fee, so it cannot disagree
with them. The fee is in the sending account's currency and is part of the amount sent; ``_fee``
keeps it.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from decimal import Decimal

__all__: list[str] = []

_RATE_DIGITS = 8
_DIFFERENT_ONLY = "Only a transfer between different currencies has a fee or rate."


@dataclass(frozen=True)
class _Terms:
    """What was given about the other side. Anything left as None stays as it is.

    ``amount`` is the other side's size, and ``rate`` what one unit sent buys. A fee of 0
    removes the fee.
    """

    amount: int | None = None
    fee: int | None = None
    rate: Decimal | str | int | None = None
    # The other account's currency; only when it has more than one, and not part of ``has_fx``.
    currency: str | None = None

    @property
    def has_fx(self) -> bool:
        """Whether a fee or a rate was given."""
        return bool(self.fee) or self.rate is not None


def _check_terms(terms: _Terms) -> None:
    from .._errors import TransactionError

    if terms.fee is not None and (type(terms.fee) is not int or terms.fee < 0):
        raise TransactionError("A fee cannot be below zero.")
    if terms.amount is not None and terms.rate is not None:
        raise TransactionError("Give the amount for the other account or the rate, not both.")


def _parse_rate(value: object) -> Decimal:
    from decimal import Decimal, InvalidOperation

    from .._errors import TransactionError

    # A float cannot hold a rate exactly.
    if isinstance(value, (str, int, Decimal)) and not isinstance(value, bool):
        try:
            rate = Decimal(value)
        except InvalidOperation:
            rate = Decimal(0)
        if rate.is_finite() and 0 < rate < 10**9:
            return rate
    raise TransactionError("A rate is a number above zero.")


def _converted(row: Any, currency: str, rate: object, fee: int) -> int:
    """Return the other side's size at a rate, rounded to its smallest unit."""
    from decimal import ROUND_HALF_UP, Decimal

    from penzo.money._currency import _exponent

    size = Decimal(abs(int(row.amount_minor)))
    places = _exponent(currency) - _exponent(row.currency)
    if row.amount_minor < 0:
        other = ((size - fee) * _parse_rate(rate)).scaleb(places)
    else:
        other = (size / _parse_rate(rate)).scaleb(places) + fee
    return int(other.to_integral_value(ROUND_HALF_UP))


def _other_size(row: Any, currency: str, terms: _Terms, fee: int = 0) -> int:
    """Return the other side's amount, signed the opposite way."""
    from .._editing._values import _amount
    from .._errors import TransactionError

    if currency == row.currency:
        if terms.has_fx:
            raise TransactionError(_DIFFERENT_ONLY)
        size = abs(int(row.amount_minor))
    elif terms.rate is not None:
        size = _amount(_converted(row, currency, terms.rate, fee))
    elif terms.amount is None:
        raise TransactionError(f"Enter the amount in {currency} for the other account.")
    else:
        size = abs(_amount(terms.amount))
    return -size if row.amount_minor > 0 else size


def _rate(row: Any, partner: Any, fee: int | None) -> Decimal | None:
    """Return a transfer's rate between currencies, seen from either side."""
    from decimal import Decimal, localcontext

    from penzo.money._currency import _exponent

    if partner is None or partner.currency == row.currency:
        return None
    sender, receiver = (row, partner) if row.amount_minor < 0 else (partner, row)
    converted = -sender.amount_minor - (fee or 0)
    if converted <= 0 or receiver.amount_minor <= 0:
        return None
    with localcontext(prec=_RATE_DIGITS):
        got = Decimal(receiver.amount_minor).scaleb(-_exponent(receiver.currency))
        return got / Decimal(converted).scaleb(-_exponent(sender.currency))
