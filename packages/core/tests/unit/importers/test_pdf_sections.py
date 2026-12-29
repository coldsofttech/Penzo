"""PDF statements that cover several accounts."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from penzo.importers import SectionRequiredError

if TYPE_CHECKING:
    from collections.abc import Callable

    from penzo.accounts import Account
    from penzo.families import FamilySession

_FIXTURES = Path(__file__).parents[2] / "fixtures" / "importers"
_Page = list[tuple[float, float, str]]
_HEADINGS = [(40, "Date"), (130, "Description"), (400, "Amount")]


def _page(title: str, *rows: tuple[float, float, str], name: str = "") -> _Page:
    named = [(400, 80, name), (400, 92, "Pot name")] if name else []
    return [(300, 40, title), *named, *((x, 120, text) for x, text in _HEADINGS), *rows]


def _row(y: float, amount: str, text: str = "") -> _Page:
    return [(40, y, "01/12/2026"), (130, y, text), (400, y, amount)]


@pytest.fixture
def account(session: FamilySession) -> Account:
    return session.accounts.create("Main", "current", "GBP", institution="Example", country="GB")


def test_one_section_is_read_at_a_time(
    session: FamilySession, account: Account, make_pdf: Callable[..., bytes]
) -> None:
    data = make_pdf(
        _page("Personal Account statement", *_row(140, "-5.00", "COFFEE")),
        _page("Pot statement", *_row(140, "0.10", "ROUND UP"), name="Holiday"),
        _page("Pot statement", name="Empty"),
    )

    with pytest.raises(SectionRequiredError) as asked:
        session.importers.read(account.id, data, file_name="a.pdf")
    assert asked.value.sections == ["Personal Account", "Pot: Holiday"]

    staged = session.importers.read(account.id, data, file_name="a.pdf", section="Pot: Holiday")
    assert [(row.description, row.amount_minor) for row in staged.rows] == [("ROUND UP", 10)]


def test_a_payee_printed_above_its_dated_row_is_kept(
    session: FamilySession, account: Account, make_pdf: Callable[..., bytes]
) -> None:
    data = make_pdf(
        _page(
            "Statement",
            *_row(140, "-5.00", "COFFEE"),
            (130, 172, "A PERSON"),
            *_row(178, "70.00"),
            (130, 184, "Reference: Parking"),
        )
    )

    staged = session.importers.read(account.id, data, file_name="a.pdf")

    assert [row.description for row in staged.rows] == ["COFFEE", "A PERSON Reference: Parking"]


def test_the_monzo_sample_reads_a_pot(session: FamilySession) -> None:
    pot = session.accounts.create("Holiday", "savings", "GBP", institution="Monzo", country="GB")
    data = (_FIXTURES / "gb" / "monzo" / "current_3.pdf").read_bytes()

    with pytest.raises(SectionRequiredError) as asked:
        session.importers.read(pot.id, data, file_name="a.pdf")
    assert asked.value.sections == ["Personal Account", "Pot: Holiday Fund"]

    staged = session.importers.read(pot.id, data, file_name="a.pdf", section="Pot: Holiday Fund")
    assert [(row.amount_minor, row.balance_minor) for row in staged.rows] == [(40, 290), (50, 250)]
