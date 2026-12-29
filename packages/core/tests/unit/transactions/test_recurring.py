from __future__ import annotations

from datetime import date, timedelta
from typing import TYPE_CHECKING

import pytest

from penzo._engine._recurring import _monthly

if TYPE_CHECKING:
    from penzo.accounts import Account
    from penzo.families import FamilySession

_START = date(2026, 1, 5)


def _days(*offsets: int) -> set[date]:
    return {_START + timedelta(days=each) for each in offsets}


@pytest.mark.parametrize(
    ("offsets", "expected"),
    [
        ((0, 31, 59), (0, 31, 59)),
        ((0, 31), ()),
        ((0, 7, 14), ()),
        ((0, 10, 31, 59), (0, 31, 59)),
        ((0, 31, 120), ()),
    ],
)
def test_runs_of_months(offsets: tuple[int, ...], expected: tuple[int, ...]) -> None:
    assert _monthly(_days(*offsets)) == _days(*expected)


def _pay(session: FamilySession, account: Account) -> list[str]:
    """Add the same payment in three months and return each category."""
    return [
        session.transactions.add(
            account.id, date(2026, month, 5), -999, description="Zzyzx Club"
        ).category_name
        for month in (1, 2, 3)
    ]


def test_the_third_month_is_filed(
    session: FamilySession, account: Account, monkeypatch: pytest.MonkeyPatch
) -> None:
    from sqlalchemy import select

    from penzo._db._vault_migrations._tables._category_tables import _CategoryRow

    with session.accounts._write() as write:
        # Subscriptions comes with Pro's categories, so it is stood in for here.
        row = write.scalar(select(_CategoryRow).where(_CategoryRow.key == "cash.cash_withdrawals"))
        assert row is not None
        row.key = "subscriptions.other_subscriptions"
        name = row.name
    monkeypatch.setattr(type(session._families), "_detects_recurring", lambda _: True)

    first, second, third = _pay(session, account)

    assert first == second != third
    assert third.endswith(name)


def test_nothing_is_filed_without_the_licence(session: FamilySession, account: Account) -> None:
    assert len(set(_pay(session, account))) == 1
