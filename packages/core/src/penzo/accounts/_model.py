from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date, datetime

    from penzo.countries import Country

    from ._account_type_enum import AccountType

__all__ = ["Account", "AccountContents", "CurrencyBalance", "TransferTarget"]


@dataclass(frozen=True)
class CurrencyBalance:
    """What an account holds in one of its other currencies. The fields are as ``Account``'s."""

    currency: str
    opening_balance_minor: int | None = None
    opening_date: date | None = None
    balance_minor: int | None = None
    balance_date: date | None = None
    net_minor: int | None = None
    net_date: date | None = None


@dataclass(frozen=True)
class Account:
    """An account owned by one profile. Identifiers are left out when it is printed."""

    id: str
    profile_id: str
    name: str
    institution: str | None
    type: AccountType
    currency: str
    country: Country
    created_at: datetime
    closed_at: datetime | None
    read_only: bool
    account_number: str | None = field(default=None, repr=False)
    sort_code: str | None = field(default=None, repr=False)
    ifsc: str | None = field(default=None, repr=False)
    routing_number: str | None = field(default=None, repr=False)
    card_ending: str | None = field(default=None, repr=False)
    email: str | None = field(default=None, repr=False)
    # Money as seen from the account: what a credit card owes is negative.
    opening_balance_minor: int | None = None
    opening_date: date | None = None
    # The opening balance plus what happened after its date. None when there is no opening.
    balance_minor: int | None = None
    balance_date: date | None = None
    # With no opening balance, what the transactions add up to. None when there are none.
    net_minor: int | None = None
    net_date: date | None = None
    # Currencies held besides ``currency``, each with its own balance.
    other_currencies: tuple[CurrencyBalance, ...] = ()

    @property
    def currencies(self) -> tuple[str, ...]:
        """Every currency the account holds, the main one first."""
        return (self.currency, *(each.currency for each in self.other_currencies))


@dataclass(frozen=True)
class AccountContents:
    """What deleting an account would remove."""

    statements: int
    transactions: int


@dataclass(frozen=True)
class TransferTarget:
    """Another profile's account that money can be transferred to, without its balance."""

    id: str
    name: str = field(repr=False)
    type: AccountType
    currency: str
    owner_name: str = field(repr=False)
