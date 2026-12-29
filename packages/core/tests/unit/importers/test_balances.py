"""The running balance check on a statement."""

from datetime import date
from typing import Literal

import pytest

from penzo.importers import BalanceCheck, ImportRow
from penzo.importers._rows._balances import _check_balances


def _rows(*values: tuple[int | None, int | None], start: int = 1) -> list[ImportRow]:
    """Rows from (amount, balance) pairs, one a day."""
    return [
        ImportRow(date(2026, 1, line), "x", amount, balance_minor=balance, line=line)
        for line, (amount, balance) in enumerate(values, start)
    ]


@pytest.mark.parametrize(
    ("values", "status"),
    [
        (((100, 100), (-30, 70), (5, 75)), "passed"),
        (((100, 100), (-30, None), (5, 75)), "passed"),
        (((100, 100), (-30, None)), "not_checked"),
        (((100, None), (-30, None)), "not_checked"),
        (((100, 100), (None, None), (5, 75)), "incomplete"),
        ((), "not_checked"),
    ],
)
def test_status(
    values: tuple[tuple[int | None, int | None], ...],
    status: Literal["passed", "failed", "incomplete", "not_checked"],
) -> None:
    assert _check_balances(_rows(*values)) == BalanceCheck(status)


def test_names_the_line_that_does_not_add_up() -> None:
    rows = _rows((100, 100), (-30, 70), (5, 80), (1, 81))
    assert _check_balances(rows) == BalanceCheck("failed", line=3, difference_minor=5)


def test_newest_first_in_any_row_order() -> None:
    rows = _rows((5, 75), (-30, 70), (100, 100))
    rows = [
        ImportRow(date(2026, 1, 4 - (r.line or 0)), "x", r.amount_minor, r.balance_minor, r.line)
        for r in rows
    ]
    assert _check_balances(rows[::-1]).status == "passed"


def test_inverted_balance() -> None:
    assert _check_balances(_rows((-100, 100), (30, 70)), invert=True).status == "passed"


def test_rows_added_by_hand_are_left_out() -> None:
    rows = [*_rows((100, 100), (-30, 70)), ImportRow(date(2026, 1, 3), "x", 9)]
    assert _check_balances(rows).status == "passed"
