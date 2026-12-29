from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from penzo.money import Currency, MoneyError

if TYPE_CHECKING:
    from penzo.families import FamilySession


def _main(session: FamilySession) -> Currency:
    # Read through a call, so mypy does not narrow it between changes.
    return session.main_currency


def test_the_main_currency_follows_the_tax_region_until_chosen(session: FamilySession) -> None:
    assert _main(session) is Currency.GBP
    session.set_tax_region("IN")
    assert _main(session) is Currency.INR
    session.set_tax_region("US")
    assert _main(session) is Currency.USD

    session.set_main_currency("EUR")
    session.set_tax_region("IN")

    assert _main(session) is Currency.EUR


@pytest.mark.parametrize("code", ["XXXX", "gbp", "ZZZ", ""])
def test_an_unknown_main_currency_is_refused(session: FamilySession, code: str) -> None:
    with pytest.raises(MoneyError):
        session.set_main_currency(code)

    assert _main(session) is Currency.GBP
