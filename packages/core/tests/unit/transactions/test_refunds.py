"""Refunds linked to the payments they return."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from penzo.transactions import TransactionError, TransactionLimitError

if TYPE_CHECKING:
    from penzo.accounts import Account
    from penzo.families import FamilySession

_PAID, _BACK = date(2025, 11, 3), date(2025, 12, 4)


def _category(session: FamilySession) -> str:
    return next(each.id for each in session.categories.list() if each.name == "Groceries")


def _both(session: FamilySession, account: Account, back: int = 3000) -> tuple[str, str]:
    paid = session.transactions.add(account.id, _PAID, -10000, category_id=_category(session))
    money = session.transactions.add(account.id, _BACK, back, description="Money back")
    return paid.id, money.id


def test_linking_needs_pro(session: FamilySession, account: Account) -> None:
    paid, money = _both(session, account)

    with pytest.raises(TransactionLimitError):
        session.transactions.link_refund(money, paid)


def test_a_refund_reduces_spending_in_the_month_it_came_back(
    linking: None, session: FamilySession, account: Account
) -> None:
    paid, money = _both(session, account)

    linked = session.transactions.link_refund(money, paid)

    assert linked.refund_of_id == paid
    assert [each.id for each in session.transactions.refunds_of(paid)] == [money]
    assert linked.category_id == _category(session)
    assert session.transactions.get(paid).refunded_minor == 3000
    month = session.transactions.money(date_from=date(2025, 12, 1))[0]
    assert (month.money_in_minor, month.money_out_minor) == (0, -3000)
    spent = session.transactions.spending(date_from=date(2025, 12, 1))
    assert spent[0].spent_minor == -3000


def test_refunds_cannot_pass_the_payment(
    linking: None, session: FamilySession, account: Account
) -> None:
    paid, money = _both(session, account, back=6000)
    again = session.transactions.add(account.id, _BACK, 6000).id
    session.transactions.link_refund(money, paid)

    assert paid not in [each.id for each in session.transactions.refund_candidates(again)]
    with pytest.raises(TransactionError):
        session.transactions.link_refund(again, paid)
    with pytest.raises(TransactionError):
        session.transactions.update(paid, amount_minor=-5000)


def test_the_refund_follows_the_payments_category(
    linking: None, session: FamilySession, account: Account
) -> None:
    paid, money = _both(session, account)
    session.transactions.link_refund(money, paid)
    other = next(each.id for each in session.categories.list() if each.name == "Housing")

    session.transactions.update(paid, category_id=other)

    assert session.transactions.get(money).category_id == other
    with pytest.raises(TransactionError):
        session.transactions.update(money, category_id=_category(session))


def test_unlinking_or_deleting_gives_back_the_old_category(
    linking: None, session: FamilySession, account: Account
) -> None:
    paid, money = _both(session, account)
    before = session.transactions.get(money).category_id
    session.transactions.link_refund(money, paid)

    session.transactions.delete(paid)

    found = session.transactions.get(money)
    assert (found.refund_of_id, found.category_id) == (None, before)
    assert session.transactions.list().totals[0].money_in_minor == 3000


def test_payments_are_found_before_the_refund_is_added(
    linking: None, session: FamilySession, account: Account
) -> None:
    paid, _ = _both(session, account)
    find = session.transactions.refund_candidates_for

    assert [each.id for each in find(account.id, 3000, _BACK)] == [paid]
    assert find(account.id, 10001, _BACK) == ()
    assert find(account.id, 3000, date(2025, 11, 2)) == ()
