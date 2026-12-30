from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from penzo.accounts import AccountLimitError
from penzo.transactions import TransactionLimitError

if TYPE_CHECKING:
    from penzo.accounts import Account
    from penzo.families import FamilySession

_OPENED = date(2026, 1, 1)


@pytest.fixture
def _any_accounts(monkeypatch: pytest.MonkeyPatch) -> None:
    """Stand in for a plan with no account limit and no Pro breakdowns."""
    _plan(monkeypatch, breakdowns=False)


@pytest.fixture
def _pro(monkeypatch: pytest.MonkeyPatch) -> None:
    _plan(monkeypatch, breakdowns=True)


def _plan(monkeypatch: pytest.MonkeyPatch, *, breakdowns: bool) -> None:
    class _Addon:
        def family_limit(self) -> int:
            return 1

        def account_limit(self, group: str, profile_type: str) -> None:
            return None

        def money_breakdowns(self) -> bool:
            return breakdowns

    monkeypatch.setattr("penzo.addons._discover._load_addons", lambda _host: [_Addon()])


def _pair(session: FamilySession) -> tuple[Account, Account]:
    first = session.accounts.create("First", "cash", "GBP")
    session.accounts.update(first.id, opening_balance_minor=10_000, opening_date=_OPENED)
    second = session.accounts.create("Second", "cash", "GBP")
    for day, amount in ((3, -1000), (5, -500), (9, -200)):
        session.transactions.add(
            first.id, date(2026, 1, day), amount, transfer_account_id=second.id
        )
    session.transactions.add(first.id, date(2026, 1, 6), -50, description="Shop")
    return first, second


@pytest.mark.usefixtures("_any_accounts")
def test_transfers_are_the_latest_with_the_periods_total(session: FamilySession) -> None:
    first, second = _pair(session)

    found = session.transactions.transfers(date_to=date(2026, 1, 8), limit=1)

    assert [(t.from_account_id, t.to_account_id, t.amount_minor) for t in found.items] == [
        (first.id, second.id, 500)
    ]
    assert [(t.currency, t.amount_minor) for t in found.totals] == [("GBP", 1500)]
    assert found.routes == ()


@pytest.mark.usefixtures("_any_accounts")
def test_routes_and_trends_need_pro(session: FamilySession) -> None:
    with pytest.raises(TransactionLimitError):
        session.transactions.transfers(by_route=True)
    with pytest.raises(AccountLimitError):
        session.accounts.balance_trend()


@pytest.mark.usefixtures("_pro")
def test_pro_adds_up_routes(session: FamilySession) -> None:
    _pair(session)

    (route,) = session.transactions.transfers(by_route=True).routes

    assert (route.amount_minor, route.count) == (1700, 3)


def test_balance_trends_come_from_the_add_on(
    session: FamilySession, monkeypatch: pytest.MonkeyPatch
) -> None:
    class _Addon:
        def money_breakdowns(self) -> bool:
            return True

        def balance_trends(self, *asked: object) -> list[object]:
            return [asked[1:]]

    monkeypatch.setattr(session._families, "_addons", [_Addon()])

    found: object = session.accounts.balance_trend(date_from=_OPENED)
    assert found == ((_OPENED, None, False),)
