from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from penzo.accounts import (
    AccountDetails,
    AccountError,
    CashAccount,
    CreditAccount,
    CurrentAccount,
    WalletAccount,
)
from penzo.accounts._validation._identifiers import _clean_identifier

if TYPE_CHECKING:
    from penzo.families import FamilySession


def test_identifiers_are_tidied_saved_and_hidden_when_printed(session: FamilySession) -> None:
    details = CurrentAccount(
        "Everyday",
        "GBP",
        "Monzo",
        account_number="1234 5678",
        sort_code="04-00-04",
        country="GB",
    )
    assert "1234" not in repr(details)
    saved = session.accounts.create(details)
    assert (saved.account_number, saved.sort_code, saved.ifsc) == ("12345678", "040004", None)
    assert "12345678" not in repr(saved)

    updated = session.accounts.update(
        saved.id, country="IN", account_number="123456789", sort_code=None, ifsc="hdfc0001234"
    )
    assert (updated.account_number, updated.sort_code, updated.ifsc) == (
        "123456789",
        None,
        "HDFC0001234",
    )
    paypal = session.accounts.create(
        WalletAccount("Online", "GBP", "Monzo", email="a@example.com", country="GB")
    )
    assert paypal.email == "a@example.com"


def test_country_is_required_or_defaults_and_limits_bank_numbers(
    session: FamilySession,
) -> None:
    saved = session.accounts.create(
        CurrentAccount("Home", "GBP", "Monzo", sort_code="040004", country="GB")
    )
    assert saved.country == "GB"
    assert session.accounts.create("Coins", "cash", "GBP").country == "GB"
    with pytest.raises(AccountError, match="Country is required"):
        session.accounts.create("No country", "savings", "GBP", institution="Acme")
    with pytest.raises(AccountError, match="sort_code"):
        session.accounts.update(saved.id, country="US")
    with pytest.raises(AccountError, match="ISO code"):
        session.accounts.update(saved.id, country="XX")


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("account_number", "12"),
        ("sort_code", "12345"),
        ("ifsc", "HDFC1001234"),
        ("routing_number", "1234"),
        ("routing_number", "123456789"),
        ("card_ending", "4111111111111111"),
        ("email", "nobody"),
        ("sort_code", 40004),
    ],
)
def test_bad_identifiers_are_refused_without_echoing_them(field: str, value: object) -> None:
    with pytest.raises(AccountError) as error:
        _clean_identifier(field, value)
    assert str(value) not in str(error.value)


def test_full_card_numbers_and_wrong_types_are_refused(session: FamilySession) -> None:
    card = "4111 1111 1111 1111"
    with pytest.raises(AccountError, match="full card number"):
        session.accounts.create(
            CreditAccount("Visa", "GBP", "HSBC", account_number=card, country="GB")
        )
    with pytest.raises(AccountError, match="cannot have"):
        session.accounts.create(AccountDetails("Cash", "cash", "GBP", sort_code="040004"))

    wallet = session.accounts.create(CashAccount("Wallet", "GBP"))
    with pytest.raises(AccountError, match="cannot have"):
        session.accounts.update(wallet.id, card_ending="1234")
    assert session.accounts.get(wallet.id).card_ending is None

    amex = session.accounts.create(
        CreditAccount("Amex", "GBP", "HSBC", card_ending="31005", country="GB")
    )
    with pytest.raises(AccountError, match="cannot have"):
        session.accounts.update(amex.id, account_type="savings")


def test_deleting_an_account_clears_its_identifiers(session: FamilySession) -> None:
    from penzo._db._vault_migrations._tables._ledger_tables import _AccountRow

    saved = session.accounts.create(
        CreditAccount("Amex", "GBP", "HSBC", card_ending="1005", country="GB")
    )
    session.accounts.delete(saved.id)
    with session._sessions()() as db:
        assert db.get_one(_AccountRow, saved.id).card_ending is None


@pytest.mark.parametrize(
    ("country", "number", "allowed"),
    [
        ("GB", "12345678", True),
        ("GB", "GB82 WEST 1234 5698 7654 32", True),
        ("GB", "2222222222222222222222", False),
        ("IN", "123456789", True),
        ("IN", "12345678", False),
        ("US", "1234", True),
        ("US", "ABCD1234", False),
        ("DE", "DE89370400440532013000", True),
        ("DE", "DE88370400440532013000", False),
        ("DE", "GB82WEST12345698765432", False),
        ("JP", "ABCD1234", True),
    ],
)
def test_account_numbers_follow_their_country(
    session: FamilySession, country: str, number: str, allowed: bool
) -> None:
    details = CurrentAccount("Main", "GBP", "Acme", account_number=number, country=country)
    if allowed:
        assert session.accounts.create(details).account_number
        return
    with pytest.raises(AccountError) as error:
        session.accounts.create(details)
    assert number not in str(error.value)


def test_card_account_numbers_are_at_most_20_characters(session: FamilySession) -> None:
    def card(number: str) -> CreditAccount:
        return CreditAccount("Card", "GBP", "Amex", account_number=number, country="GB")

    with pytest.raises(AccountError, match="4 to 20"):
        session.accounts.create(card("2" * 21))
    assert session.accounts.create(card("2" * 20)).account_number == "2" * 20
