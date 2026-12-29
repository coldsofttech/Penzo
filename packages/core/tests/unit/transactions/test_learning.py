from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, Any

import pytest

if TYPE_CHECKING:
    from penzo.accounts import Account
    from penzo.families import FamilySession


def _add(session: FamilySession, account: Account, amount: int, **more: Any) -> Any:
    return session.transactions.add(account.id, date(2026, 1, 2), amount, **more)


@pytest.fixture
def licensed(session: FamilySession, monkeypatch: pytest.MonkeyPatch) -> FamilySession:
    monkeypatch.setattr(type(session._families), "_learns_categories", lambda _: True)
    return session


def test_a_changed_category_is_used_next_time(licensed: FamilySession, account: Account) -> None:
    treats = licensed.categories.create("Treats").id
    first = _add(licensed, account, -100, description="CARD PAYMENT Corner Cafe 123")
    licensed.transactions.update(first.id, category_id=treats)

    assert _add(licensed, account, -200, description="Corner Cafe 456").category_id == treats
    assert _add(licensed, account, 200, description="Corner Cafe").category_id != treats


def test_a_general_merchant_is_not_learned(licensed: FamilySession, account: Account) -> None:
    treats = licensed.categories.create("Treats").id
    first = _add(licensed, account, -100, description="gift for Sam")
    licensed.transactions.update(first.id, category_id=treats)

    assert _add(licensed, account, -100, description="window cleaning").category_id != treats
    assert _add(licensed, account, -100, description="gift for Sam").category_id == treats


def test_nothing_is_learned_without_the_licence(session: FamilySession, account: Account) -> None:
    treats = session.categories.create("Treats").id
    first = _add(session, account, -100, description="Corner Cafe")
    session.transactions.update(first.id, category_id=treats)

    assert _add(session, account, -100, description="Corner Cafe").category_id != treats
