from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from penzo.accounts import Account
    from penzo.families import FamilySession


def _pay(session: FamilySession, account: Account) -> list[str]:
    """Add the same payment in three months and return each category."""
    return [
        session.transactions.add(
            account.id, date(2026, month, 5), -999, description="Zzyzx Club"
        ).category_name
        for month in (1, 2, 3)
    ]


def test_nothing_is_filed_without_the_licence(session: FamilySession, account: Account) -> None:
    assert len(set(_pay(session, account))) == 1
