"""What the core does for suggested transfers. The add-on finds them."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from penzo.transactions import TransactionLimitError

if TYPE_CHECKING:
    from penzo.accounts import Account
    from penzo.families import FamilySession


def _day(number: int) -> date:
    return date(2026, 1, number)


@pytest.fixture
def savings(session: FamilySession) -> Account:
    return session.accounts.create(
        "Savings", "savings", "GBP", institution="Barclays", country="GB"
    )


def _pair(session: FamilySession, one: str, two: str, later: int = 2) -> tuple[str, str]:
    out = session.transactions.add(one, _day(1), -5000, description="Out")
    got = session.transactions.add(two, _day(later), 5000, description="In")
    return out.id, got.id


def test_nothing_is_suggested_without_pro(
    session: FamilySession, account: Account, savings: Account
) -> None:
    out, got = _pair(session, account.id, savings.id)

    assert session.transactions.transfer_suggestions() == ()
    with pytest.raises(TransactionLimitError):
        session.transactions.confirm_transfer(out, got)


def test_a_card_payment_is_left_out_of_totals_even_alone(
    linking: None, session: FamilySession, account: Account
) -> None:
    session.transactions.add(account.id, _day(1), -5000, description="Credit card payment")

    assert session.transactions.list().totals[0].money_out_minor == 0


def test_suggestions_come_from_the_add_on(
    session: FamilySession, monkeypatch: pytest.MonkeyPatch
) -> None:
    class _Addon:
        def transfer_suggestions(self) -> bool:
            return True

        def suggested_transfers(self, _family: object, days: int) -> list[int]:
            return [days]

        def confirm_transfer(self, _family: object, *asked: object) -> None:
            confirmed.append(asked)

    confirmed: list[object] = []
    monkeypatch.setattr(session._families, "_addons", [_Addon()])

    found: object = session.transactions.transfer_suggestions()
    assert found == (3,)
    session.transactions.confirm_transfer("out", "in")
    assert confirmed == [("out", "in", 3)]
    # An add-on too old to dismiss reads as not included.
    with pytest.raises(TransactionLimitError):
        session.transactions.dismiss_transfer("out", "in")
