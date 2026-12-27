from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import datetime

    from penzo.countries import Country

    from ._account_type_enum import AccountType

__all__ = ["Account", "AccountContents"]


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


@dataclass(frozen=True)
class AccountContents:
    """What deleting an account would remove."""

    statements: int
    transactions: int
