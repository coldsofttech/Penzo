from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from penzo.transactions import (
    LockedValueError,
    TransactionError,
    TransactionFilter,
    TransactionLimitError,
    TransactionNotFoundError,
)

if TYPE_CHECKING:
    from penzo.accounts import Account
    from penzo.family import FamilySession


def _category(session: FamilySession, name: str) -> str:
    return session.categories.create(name).id


def test_add_list_and_total(session: FamilySession, account: Account) -> None:
    session.transactions.add(account.id, date(2026, 1, 2), -1250, description="Tesco 42")
    session.transactions.add(account.id, date(2026, 1, 3), 5000, description="Refund")

    page = session.transactions.list()

    assert [each.amount_minor for each in page.items] == [5000, -1250]
    assert page.total_count == 2
    total = page.totals[0]
    assert (total.money_in_minor, total.money_out_minor, total.net_minor) == (5000, -1250, 3750)
    assert page.items[1].merchant == "Tesco"
    assert page.items[1].category_name
    assert session.transactions.merchant_names()


def test_filters(session: FamilySession, account: Account) -> None:
    food = _category(session, "Treats")
    session.transactions.add(account.id, date(2026, 1, 2), -1250, note="100% cocoa")
    session.transactions.add(account.id, date(2026, 2, 2), -90, category_id=food, merchant="Shop")

    def count(**wanted: object) -> int:
        return session.transactions.list(TransactionFilter(**wanted)).total_count  # type: ignore[arg-type]

    assert count(search="100%") == 1
    assert count(search="%") == 1
    assert count(category_id=food) == 1
    assert count(merchant="shop") == 1
    assert count(date_from=date(2026, 2, 1)) == 1
    assert count(date_to=date(2026, 1, 31)) == 1
    assert count(min_amount="1") == 1
    assert count(max_amount="0.90") == 1
    assert count(account_id=account.id) == 2
    with pytest.raises(TransactionError):
        count(min_amount="-1")


def test_quick_filters(session: FamilySession, account: Account) -> None:
    food = _category(session, "Treats")
    session.transactions.add(account.id, date(2026, 1, 2), -100)
    session.transactions.add(account.id, date(2026, 1, 3), 500, category_id=food, merchant="Shop")

    def amounts(**wanted: object) -> list[int]:
        page = session.transactions.list(TransactionFilter(**wanted))  # type: ignore[arg-type]
        return [each.amount_minor for each in page.items]

    assert amounts(direction="in") == [500]
    assert amounts(direction="out") == [-100]
    assert amounts(uncategorised=True) == [-100]
    assert amounts(no_merchant=True) == [-100]
    with pytest.raises(TransactionError):
        amounts(direction="sideways")


def test_edit_and_delete_a_manual_one(session: FamilySession, account: Account) -> None:
    added = session.transactions.add(account.id, date(2026, 1, 2), -100)

    changed = session.transactions.update(added.id, amount_minor=-200, note="two\nlines")

    assert (changed.amount_minor, changed.note) == (-200, "two\nlines")
    session.transactions.delete(added.id)
    with pytest.raises(TransactionNotFoundError):
        session.transactions.get(added.id)


def test_imported_date_and_amount_are_locked(session: FamilySession, account: Account) -> None:
    csv = b"Date,Description,Amount\n02/01/2026,Tesco Stores,-12.50\n"
    staged = session.importers.read(account.id, csv, file_name="a.csv")
    session.importers.commit(staged)
    row = session.transactions.list().items[0]

    assert (row.imported, row.merchant) == (True, "Tesco")
    with pytest.raises(LockedValueError):
        session.transactions.update(row.id, amount_minor=-1)
    with pytest.raises(LockedValueError):
        session.transactions.delete(row.id)
    assert session.transactions.update(row.id, merchant="Corner shop").merchant == "Corner shop"


def test_an_imported_description_can_be_overridden(
    session: FamilySession, account: Account
) -> None:
    csv = b"Date,Description,Amount\n02/01/2026,Tesco Stores,-12.50\n"
    staged = session.importers.read(account.id, csv, file_name="a.csv")
    session.importers.commit(staged)
    row = session.transactions.list().items[0]

    changed = session.transactions.update(row.id, description="Weekly shop")
    assert (changed.description, changed.original_description) == ("Weekly shop", "Tesco Stores")
    changed = session.transactions.update(row.id, description="Food")
    assert changed.original_description == "Tesco Stores"
    for words in ("tesco stores", "food"):
        assert session.transactions.list(TransactionFilter(search=words)).total_count == 1
    again = session.importers.read(account.id, csv, file_name="b.csv")
    assert [each.duplicate for each in again.rows] == [True]

    # The database itself refuses to lose the bank's wording.
    from sqlalchemy import text
    from sqlalchemy.exc import IntegrityError

    with pytest.raises(IntegrityError), session.accounts._write() as vault:
        vault.execute(text("UPDATE txn SET original_description = 'Other'"))

    restored = session.transactions.update(row.id, description="Tesco Stores")
    assert (restored.description, restored.original_description) == ("Tesco Stores", None)


def test_removing_a_category_moves_its_transactions(
    session: FamilySession, account: Account
) -> None:
    gone = _category(session, "Treats")
    added = session.transactions.add(account.id, date(2026, 1, 2), -1, category_id=gone)

    session.categories.delete(gone)

    assert session.transactions.get(added.id).category_id != gone


def test_bulk_change_needs_pro(session: FamilySession, account: Account) -> None:
    with pytest.raises(TransactionLimitError):
        session.transactions.set_category([], _category(session, "Treats"))


@pytest.mark.usefixtures("pro")
def test_bulk_change(session: FamilySession, account: Account) -> None:
    food = _category(session, "Treats")
    ids = [session.transactions.add(account.id, date(2026, 1, 2), -1).id for _ in range(3)]

    assert session.transactions.set_category(ids, food) == 3
    assert session.transactions.list(TransactionFilter(category_id=food)).total_count == 3


def test_refund(session: FamilySession, account: Account) -> None:
    food = _category(session, "Treats")

    added = session.transactions.add(account.id, date(2026, 1, 2), 500, category_id=food)

    assert added.category_id == food


def test_opening_balance(session: FamilySession, account: Account) -> None:
    assert (account.balance_minor, account.net_minor) == (None, None)
    session.accounts.update(
        account.id, opening_balance_minor=10_000, opening_date=date(2026, 1, 31)
    )
    session.transactions.add(account.id, date(2026, 1, 31), -500)
    session.transactions.add(account.id, date(2026, 2, 1), -300)

    held = session.accounts.get(account.id)

    assert (held.balance_minor, held.balance_date) == (9_700, date(2026, 2, 1))
    cleared = session.accounts.update(account.id, opening_balance_minor=None, opening_date=None)
    assert cleared.balance_minor is None
    assert (cleared.net_minor, cleared.net_date) == (-800, date(2026, 2, 1))


@pytest.mark.parametrize(
    "sort", ["category", "subcategory", "account", "note", "currency", "amount"]
)
def test_sorts_by_each_column(session: FamilySession, account: Account, sort: str) -> None:
    food = _category(session, "Aardvark")
    session.transactions.add(account.id, date(2026, 1, 2), -200, category_id=food, note="b")
    session.transactions.add(account.id, date(2026, 1, 3), -100, note="A")

    up = session.transactions.list(sort=sort, descending=False)
    down = session.transactions.list(sort=sort)

    assert [each.id for each in up.items] == [each.id for each in down.items][::-1]
    if sort == "category":
        assert up.items[0].category_name == "Aardvark"
    if sort == "note":
        assert [each.note for each in up.items] == ["A", "b"]
