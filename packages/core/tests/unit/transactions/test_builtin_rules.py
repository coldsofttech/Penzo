from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from penzo.accounts import Account
    from penzo.families import FamilySession


@pytest.mark.parametrize(
    ("description", "amount", "merchant", "category"),
    [
        ("income", 150000, "Employer", "Income / Salary"),
        ("March salary", 150000, "Employer", "Income / Salary"),
        ("savings interest", 120, "Other", "Income / Interest"),
        ("income tax refund", 5000, "Other", "Income / Refunds"),
        ("rental income", 5000, "Other", "Income / Other income"),
        ("gift from Sam", 2000, "Other", "Income / Other income"),
        ("gift for Sam", -2000, "Other", "Other / Uncategorised"),
        ("income tax", -2000, "Other", "Other / Uncategorised"),
        ("flat rent", -90000, "Other", "Housing / Rent"),
        ("ATM Tesco", -2000, "Tesco", "Cash / Cash withdrawals"),
        ("Tesco salary", 90000, "Tesco", "Income / Salary"),
    ],
)
def test_hand_entries(
    session: FamilySession,
    account: Account,
    description: str,
    amount: int,
    merchant: str,
    category: str,
) -> None:
    added = session.transactions.add(account.id, date(2026, 1, 2), amount, description=description)

    assert (added.merchant, added.category_name) == (merchant, category)


def test_add_on_rules_come_first_and_bad_ones_are_left_out() -> None:
    from decimal import Decimal

    from penzo._engine._builtin import _builtin, _compile

    extra = _compile(
        [
            {"direction": "out", "category": "a.b", "words": ["rent"]},
            {"direction": "sideways", "category": "a.b", "words": ["x"]},
            {"direction": "out", "category": "a.b", "words": "x"},
            {"direction": "out", "category": "a.b", "words": [" "]},
        ]
    )

    assert len(extra) == 1
    assert (_builtin("rent", Decimal(-1), extra) or {})["category"] == "a.b"
    assert (_builtin("atm rent", Decimal(-1), extra) or {})["category"] == "cash.cash_withdrawals"


def test_conditions_on_the_account_and_amount() -> None:
    from decimal import Decimal

    from penzo._engine._builtin import _builtin, _compile

    extra = _compile(
        [
            {"direction": "in", "category": "card", "account_type": ["credit"]},
            {"direction": "out", "category": "uk", "words": ["dd"], "country": ["GB"]},
            {"direction": "out", "category": "small", "words": ["fuel"], "max_amount": 10},
            {"direction": "out", "category": "a", "country": ["GB"]},
        ]
    )

    def found(text: str, amount: int, account: tuple[str, str] | None) -> str | None:
        rule = _builtin(text, Decimal(amount), extra, account)
        return rule["category"] if rule else None

    assert len(extra) == 3
    assert found("thanks", 50, ("GB", "credit")) == "card"
    assert found("refund", 50, ("GB", "credit")) == "income.refunds"
    assert found("thanks", 50, ("GB", "current")) is None
    assert found("dd", -5, ("GB", "current")) == "uk"
    assert found("dd", -5, ("US", "current")) is None
    assert found("fuel", -5, None) == "small"
    assert found("fuel", -50, None) == "transport.fuel"
