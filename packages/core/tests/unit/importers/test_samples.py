"""What an add-on is given to make a sample of a statement."""

from __future__ import annotations

from pathlib import Path

import pytest

from penzo.importers import (
    StatementError,
    statement_cells,
    statement_layout,
    statement_tables,
    statement_words,
    support_email,
)

_FIXTURES = Path(__file__).parents[2] / "fixtures" / "importers" / "gb"


def test_layout_gives_each_page_its_size_and_positioned_words() -> None:
    pages = statement_layout((_FIXTURES / "barclays" / "current_3.pdf").read_bytes())

    width, height, words = pages[0]
    assert width > 0
    assert height > 0
    assert {"text", "x0", "x1", "top", "bottom"} <= set(words[0])


def test_cells_are_given_as_written_with_their_delimiter() -> None:
    assert statement_cells(b"Date; Amount\n\n02/03/2026;1,50\n") == (
        ";",
        [["Date", " Amount"], [], ["02/03/2026", "1,50"]],
    )


def test_tables_are_given_for_every_account_in_a_file() -> None:
    found = statement_tables((_FIXTURES / "monzo" / "current_3.pdf").read_bytes())

    assert len(found) == 2
    assert all(columns and rows for columns, rows in found)


def test_an_unreadable_file_is_refused() -> None:
    with pytest.raises(StatementError):
        statement_tables(b"nothing to see")


def test_words_and_support_address() -> None:
    assert "description" in statement_words()
    assert "@" in support_email()
