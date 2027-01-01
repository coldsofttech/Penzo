from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from penzo.families import FamilySession


@pytest.fixture
def _no_account_limit(monkeypatch: pytest.MonkeyPatch) -> None:
    """Stand in for an add-on that allows any number of accounts."""

    class _Addon:
        def family_limit(self) -> int:
            return 1

        def account_limit(self, group: str, profile_type: str) -> None:
            return None

    monkeypatch.setattr("penzo.addons._discover._load_addons", lambda _host: [_Addon()])


@pytest.mark.usefixtures("_no_account_limit")
def test_cash_with_no_bank_is_apart_from_other_accounts_with_none(session: FamilySession) -> None:
    for name, kind, bank, amount in (
        ("Purse", "cash", None, 1000),
        ("Jar", "cash", None, -849),
        ("Loan", "other", None, 500),
        ("Club", "other", "Acme", 200),
    ):
        made = session.accounts.create(name, kind, "GBP", institution=bank)
        session.transactions.add(made.id, date(2026, 1, 1), amount, description=name)

    flows = session.transactions.money(by="institution")

    assert [(f.key, f.label, f.money_in_minor, f.money_out_minor) for f in flows] == [
        ("", "", 500, 0),
        ("\0cash", "Cash", 1000, 849),
        ("Acme", "Acme", 200, 0),
    ]


@pytest.fixture
def _breakdowns(monkeypatch: pytest.MonkeyPatch) -> None:
    """Stand in for an add-on that unlocks the breakdowns."""

    class _Addon:
        def family_limit(self) -> int:
            return 1

        def money_breakdowns(self) -> bool:
            return True

    monkeypatch.setattr("penzo.addons._discover._load_addons", lambda _host: [_Addon()])


@pytest.mark.usefixtures("_breakdowns")
def test_months_follow_the_start_day_and_a_category_narrows_them(session: FamilySession) -> None:
    session.set_month_start_day(25)
    account = session.accounts.create("Purse", "cash", "GBP")
    for day, amount in ((date(2026, 1, 24), -100), (date(2026, 1, 25), -200)):
        session.transactions.add(account.id, day, amount, description="Spend")

    flows = session.transactions.money(by="month")

    assert [(f.key, f.money_out_minor) for f in flows] == [("2025-12", 100), ("2026-01", 200)]
    (category,) = session.transactions.spending()
    assert session.transactions.money(category_id=category.category_id)[0].money_out_minor == 300
    assert session.transactions.money(category_id="unknown") == ()
