from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from penzo.accounts import (
    AccountDetails,
    AccountError,
    AccountType,
    CashAccount,
    CreditAccount,
    CurrentAccount,
    OtherAccount,
    SavingsAccount,
    WalletAccount,
)
from penzo.institutions import Institution
from penzo.money import Currency

if TYPE_CHECKING:
    from penzo.family import FamilySession


@pytest.mark.parametrize(
    ("kind", "expected"),
    [
        (CurrentAccount, AccountType.CURRENT),
        (SavingsAccount, AccountType.SAVINGS),
        (CreditAccount, AccountType.CREDIT),
        (WalletAccount, AccountType.WALLET),
    ],
)
def test_these_accounts_need_a_institution(kind: type, expected: AccountType) -> None:
    details = kind("Name", Currency.GBP, Institution.MONZO, country="GB")
    assert (details.account_type, details.institution) == (expected, Institution.MONZO)
    with pytest.raises(TypeError):
        kind("Name", Currency.GBP, country="GB")
    with pytest.raises(TypeError):
        kind("Name", Currency.GBP, Institution.MONZO)
    for missing in (None, "", "  "):
        with pytest.raises(AccountError):
            kind("Name", Currency.GBP, missing, country="GB")


def test_other_types_set_their_type_and_institution() -> None:
    assert CashAccount("Wallet", "GBP") == CashAccount("Wallet", "GBP")
    assert CashAccount("Wallet", "GBP").account_type == AccountType.CASH
    assert OtherAccount("Gift", "GBP").institution is None
    assert OtherAccount("Gift", "GBP", institution="Acme").institution == "Acme"
    assert AccountDetails("Joint", "current", "GBP", country="GB").institution is None


def test_create_takes_an_object(session: FamilySession) -> None:
    saved = session.accounts.create(
        CreditAccount("Amex", Currency.GBP, Institution.AMERICAN_EXPRESS, country="GB")
    )
    assert (saved.name, saved.type, saved.currency, saved.institution) == (
        "Amex",
        AccountType.CREDIT,
        "GBP",
        "American Express",
    )
    with pytest.raises(TypeError):
        session.accounts.create(CashAccount("Wallet", "GBP"), institution="Acme")
    with pytest.raises(AccountError):
        session.accounts.create("Missing type and currency")
