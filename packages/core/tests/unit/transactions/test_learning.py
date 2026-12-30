from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from penzo.accounts import Account
    from penzo.families import FamilySession


def _add(session: FamilySession, account: Account, amount: int, **more: Any) -> Any:
    return session.transactions.add(account.id, date(2026, 1, 2), amount, **more)


def test_nothing_is_learned_without_the_licence(session: FamilySession, account: Account) -> None:
    treats = session.categories.create("Treats").id
    first = _add(session, account, -100, description="Corner Cafe")
    session.transactions.update(first.id, category_id=treats)

    assert _add(session, account, -100, description="Corner Cafe").category_id != treats
