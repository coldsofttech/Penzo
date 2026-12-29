from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from penzo.transactions import TransactionFilter

if TYPE_CHECKING:
    from penzo.accounts import Account
    from penzo.families import FamilySession


@pytest.mark.parametrize(
    ("search", "found"),
    [
        ("tesco", 1),
        ("sweet", 2),
        ("sweet treats", 2),
        ("treats / sweet", 2),
        ("refunds", 1),
        ("gbp", 3),
        ("12.50", 1),
        ("-£12.50", 1),
        ("90", 1),
        ("02/01/2026", 1),
        ("2026-02", 1),
        ("jan 2026", 2),
        ("3 january", 1),
        ("2026", 3),
        ("tesco treats", 1),
        ("tesco refunds", 0),
        ("nowhere", 0),
    ],
)
def test_search(session: FamilySession, account: Account, search: str, found: int) -> None:
    treats = session.categories.create("Treats")
    sweet = session.categories.create("Sweet", parent_id=treats.id)
    add = session.transactions.add
    add(account.id, date(2026, 1, 2), -1250, description="Tesco 42", category_id=sweet.id)
    add(account.id, date(2026, 1, 3), -9000, merchant="Shop", category_id=sweet.id)
    add(account.id, date(2026, 2, 5), 700, description="Refund")

    page = session.transactions.list(TransactionFilter(search=search))

    assert page.total_count == found


@pytest.mark.parametrize(
    "search", ["Everyday", "monzo", "current", "admin", "shop", "everyday shop"]
)
def test_search_by_account_bank_type_profile_and_merchant_type(
    session: FamilySession, search: str
) -> None:
    account = session.accounts.create(
        "Everyday", "current", "GBP", institution="Monzo", country="GB"
    )
    session.transactions.add(account.id, date(2026, 1, 2), -100, merchant="Tesco")

    page = session.transactions.list(TransactionFilter(search=search))

    assert page.total_count == 1
