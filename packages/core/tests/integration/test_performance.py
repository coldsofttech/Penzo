"""Opening a large family and importing a long statement stay within their targets."""

from __future__ import annotations

import runpy
from datetime import date, timedelta
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest

if TYPE_CHECKING:
    from collections.abc import Callable

    import penzo
    from penzo.accounts import Account
    from penzo.families import FamilySession

pytestmark = pytest.mark.integration

_OPEN_SECONDS = 3.0
_IMPORT_SECONDS = 30.0
_ROWS = 1000
_ROWS_PER_PAGE = 50
_COLUMNS = (40, 110, 330, 410, 500)
_HEADINGS = ("Date", "Description", "Money out", "Money in", "Balance")


def _year_statement() -> bytes:
    """A 12-month PDF statement of ``_ROWS`` payments with a running balance."""
    build = runpy.run_path(str(Path(__file__).parents[1] / "unit/importers/conftest.py"))["pdf"]
    pages: list[list[tuple[float, float, str]]] = []
    for number in range(_ROWS):
        line = number % _ROWS_PER_PAGE
        if not line:
            pages.append([(x, 60, text) for x, text in zip(_COLUMNS, _HEADINGS, strict=True)])
        day = date(2025, 1, 1) + timedelta(days=number * 365 // _ROWS)
        cells = (f"{day:%d %b %Y}", f"PAYMENT {number}", "1.00", "", f"{5000 - number - 1:.2f}")
        pages[-1] += [
            (x, 75 + line * 14, text) for x, text in zip(_COLUMNS, cells, strict=True) if text
        ]
    return bytes(build(*pages))


def test_a_large_family_opens_quickly(
    c: penzo.Client, filled: FamilySession, within: Callable[..., Any]
) -> None:
    def _open() -> int:
        with c.families.login("Smith", "password123456") as opened:
            return int(opened.transactions.list(page_size=50).total_count)

    assert within(_OPEN_SECONDS, _open, "open") == 100_000


def test_a_year_long_pdf_imports_quickly_into_a_large_family(
    filled: FamilySession, account: Account, within: Callable[..., Any]
) -> None:
    data = _year_statement()

    def _import() -> int:
        staged = filled.importers.read(account.id, data, file_name="year.pdf")
        filled.importers.commit(staged)
        return len(staged.rows)

    assert within(_IMPORT_SECONDS, _import, "import") == _ROWS
