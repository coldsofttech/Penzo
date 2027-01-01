"""Refunds linked to the payments they return."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, cast

import pytest

from penzo._db._vault_migrations._tables._link_tables import _RefundRow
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


def _link(session: FamilySession, money: str, paid: str) -> None:
    """Write a link as the refunds add-on does, to check how the core keeps it."""
    with session.accounts._write() as db:
        row, line = session.transactions._found(db, money)
        _, paid_line = session.transactions._found(db, paid)
        db.add(_RefundRow(refund_id=row.id, payment_id=paid, category_id=line.category_id))
        line.category_id = paid_line.category_id


def test_linking_needs_pro(session: FamilySession, account: Account) -> None:
    paid, money = _both(session, account)

    with pytest.raises(TransactionLimitError):
        session.transactions.link_refund(money, paid)


def test_a_refund_reduces_spending_in_the_month_it_came_back(
    session: FamilySession, account: Account
) -> None:
    paid, money = _both(session, account)

    _link(session, money, paid)
    linked = session.transactions.get(money)

    assert linked.refund_of_id == paid
    assert [each.id for each in session.transactions.refunds_of(paid)] == [money]
    assert linked.category_id == _category(session)
    assert session.transactions.get(paid).refunded_minor == 3000
    month = session.transactions.money(date_from=date(2025, 12, 1))[0]
    assert (month.money_in_minor, month.money_out_minor) == (0, -3000)
    spent = session.transactions.spending(date_from=date(2025, 12, 1))
    assert spent[0].spent_minor == -3000


def test_a_payment_cannot_drop_below_its_refunds(session: FamilySession, account: Account) -> None:
    paid, money = _both(session, account, back=6000)
    _link(session, money, paid)

    with pytest.raises(TransactionError):
        session.transactions.update(paid, amount_minor=-5000)


def test_the_refund_follows_the_payments_category(session: FamilySession, account: Account) -> None:
    paid, money = _both(session, account)
    _link(session, money, paid)
    other = next(each.id for each in session.categories.list() if each.name == "Housing")

    session.transactions.update(paid, category_id=other)

    assert session.transactions.get(money).category_id == other
    with pytest.raises(TransactionError):
        session.transactions.update(money, category_id=_category(session))


def test_unlinking_or_deleting_gives_back_the_old_category(
    session: FamilySession, account: Account
) -> None:
    paid, money = _both(session, account)
    before = session.transactions.get(money).category_id
    _link(session, money, paid)

    session.transactions.delete(paid)

    found = session.transactions.get(money)
    assert (found.refund_of_id, found.category_id) == (None, before)
    assert session.transactions.list().totals[0].money_in_minor == 3000


def test_finding_and_linking_come_from_the_add_on(
    session: FamilySession, account: Account, monkeypatch: pytest.MonkeyPatch
) -> None:
    class _Addon:
        def refund_links(self) -> bool:
            return True

        def refund_candidates(self, _family: object, *asked: object) -> list[object]:
            return [asked]

        def link_refund(self, _family: object, *asked: object) -> None:
            linked.append(asked)

    linked: list[object] = []
    paid, money = _both(session, account)
    monkeypatch.setattr(session._families, "_addons", [_Addon()])

    found = session.transactions.refund_candidates_for(account.id, 3000, _BACK)
    session.transactions.link_refund(money, paid)

    assert cast("object", found) == (("GBP", 3000, _BACK, None),)
    assert linked == [(money, paid)]
