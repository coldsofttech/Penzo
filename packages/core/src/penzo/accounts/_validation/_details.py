"""What you type to add an account. ``Accounts.create`` checks it."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

from .._account_type_enum import AccountType

if TYPE_CHECKING:
    from datetime import date

    from penzo.countries import Country
    from penzo.institutions import Institution
    from penzo.money import Currency


__all__ = [
    "AccountDetails",
    "CashAccount",
    "CreditAccount",
    "CurrentAccount",
    "OtherAccount",
    "SavingsAccount",
    "WalletAccount",
]


@dataclass(frozen=True)
class AccountDetails:
    """The details of a new account of any type."""

    name: str
    account_type: AccountType | str
    currency: Currency | str
    institution: Institution | str | None = None
    country: Country | str | None = field(default=None, kw_only=True)
    account_number: str | None = field(default=None, repr=False, kw_only=True)
    sort_code: str | None = field(default=None, repr=False, kw_only=True)
    ifsc: str | None = field(default=None, repr=False, kw_only=True)
    routing_number: str | None = field(default=None, repr=False, kw_only=True)
    card_ending: str | None = field(default=None, repr=False, kw_only=True)
    email: str | None = field(default=None, repr=False, kw_only=True)
    opening_balance_minor: int | None = field(default=None, kw_only=True)
    opening_date: date | None = field(default=None, kw_only=True)


class _InstitutionAccount(AccountDetails):
    """An account that is always held with an institution."""

    def __init__(
        self,
        account_type: AccountType,
        name: str,
        currency: Currency | str,
        institution: Institution | str,
        **details: Any,
    ) -> None:
        from ._rules import _require_institution

        _require_institution(account_type, isinstance(institution, str) and institution.strip())
        super().__init__(name, account_type, currency, institution, **details)


class _DepositAccount(_InstitutionAccount):
    """An account that money is paid into, with the numbers printed on its statements."""

    _type: AccountType

    def __init__(
        self,
        name: str,
        currency: Currency | str,
        institution: Institution | str,
        *,
        country: Country | str,
        account_number: str | None = None,
        sort_code: str | None = None,
        ifsc: str | None = None,
        routing_number: str | None = None,
    ) -> None:
        super().__init__(
            self._type,
            name,
            currency,
            institution,
            country=country,
            account_number=account_number,
            sort_code=sort_code,
            ifsc=ifsc,
            routing_number=routing_number,
        )


class CurrentAccount(_DepositAccount):
    """A current (checking) account."""

    _type = AccountType.CURRENT


class SavingsAccount(_DepositAccount):
    """A savings account."""

    _type = AccountType.SAVINGS


class CreditAccount(_InstitutionAccount):
    """A credit card or finance account."""

    def __init__(
        self,
        name: str,
        currency: Currency | str,
        institution: Institution | str,
        *,
        country: Country | str,
        card_ending: str | None = None,
        account_number: str | None = None,
    ) -> None:
        super().__init__(
            AccountType.CREDIT,
            name,
            currency,
            institution,
            country=country,
            card_ending=card_ending,
            account_number=account_number,
        )


class WalletAccount(_InstitutionAccount):
    """A digital wallet or e-money balance, such as PayPal or Wise."""

    def __init__(
        self,
        name: str,
        currency: Currency | str,
        institution: Institution | str,
        *,
        country: Country | str,
        email: str | None = None,
    ) -> None:
        super().__init__(
            AccountType.WALLET, name, currency, institution, country=country, email=email
        )


class CashAccount(AccountDetails):
    """Notes and coins."""

    def __init__(
        self, name: str, currency: Currency | str, *, country: Country | str | None = None
    ) -> None:
        super().__init__(name, AccountType.CASH, currency, country=country)


class OtherAccount(AccountDetails):
    """Any other kind of account."""

    def __init__(
        self,
        name: str,
        currency: Currency | str,
        *,
        country: Country | str | None = None,
        institution: Institution | str | None = None,
        account_number: str | None = None,
    ) -> None:
        super().__init__(
            name,
            AccountType.OTHER,
            currency,
            institution,
            country=country,
            account_number=account_number,
        )
