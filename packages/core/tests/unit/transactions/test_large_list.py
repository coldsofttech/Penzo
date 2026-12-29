"""The list at 100,000 transactions (PZ-TXN-08). Run with ``-m slow --no-cov``."""

from __future__ import annotations

import time
from datetime import date, timedelta
from typing import TYPE_CHECKING, Any

import pytest

from penzo.transactions import TransactionFilter

if TYPE_CHECKING:
    from penzo.accounts import Account
    from penzo.families import FamilySession

pytestmark = pytest.mark.slow

_COUNT = 100_000
# Generous, so a slow machine passes and only a real regression fails.
_MOST_SECONDS = 3.0
_SORTS = (
    "date",
    "amount",
    "merchant",
    "description",
    "category",
    "subcategory",
    "account",
    "note",
    "currency",
)


@pytest.fixture
def filled(session: FamilySession, account: Account) -> FamilySession:
    """Write the rows straight to the vault: importing them is not what is timed."""
    from sqlalchemy import insert

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow, _TxnRow
    from penzo.data import new_id, utc_now

    now, start = utc_now(), date(2016, 1, 1)
    rows: list[dict[str, Any]] = []
    lines: list[dict[str, Any]] = []
    for number in range(_COUNT):
        txn_id, amount = new_id(), -(number % 5000 + 1)
        rows.append(
            {
                "id": txn_id,
                "created_at": now,
                "account_id": account.id,
                "date": start + timedelta(days=number % 3650),
                "description": f"CARD PAYMENT {number}",
                "amount_minor": amount,
                "currency": "GBP",
                "merchant": f"Shop {number % 500}",
            }
        )
        lines.append({"id": new_id(), "txn_id": txn_id, "amount_minor": amount, "currency": "GBP"})
    with session.accounts._write() as vault:
        vault.execute(insert(_TxnRow), rows)
        vault.execute(insert(_TxnLineRow), lines)
    return session


def _timed(session: FamilySession, wanted: TransactionFilter | None = None, **page: Any) -> Any:
    started = time.perf_counter()
    found = session.transactions.list(wanted, **page)
    taken = time.perf_counter() - started
    print(f"{taken:.2f}s {page} {wanted and wanted.search}")  # noqa: T201
    assert taken < _MOST_SECONDS, f"{page} took {taken:.2f}s"
    return found


def test_pages_stay_quick(filled: FamilySession) -> None:
    for number in (1, 1000, 2000):
        found = _timed(filled, page=number, page_size=50)
        assert (found.total_count, len(found.items)) == (_COUNT, 50)


@pytest.mark.parametrize("sort", _SORTS)
def test_sorting_stays_quick(filled: FamilySession, sort: str) -> None:
    assert len(_timed(filled, sort=sort, page_size=50).items) == 50


@pytest.mark.parametrize(
    "wanted",
    [
        TransactionFilter(search="payment 99999"),
        TransactionFilter(merchant="Shop 7"),
        TransactionFilter(date_from=date(2020, 1, 1), date_to=date(2020, 12, 31)),
        TransactionFilter(min_amount="10", max_amount="20"),
        TransactionFilter(direction="out"),
        TransactionFilter(uncategorised=True),
    ],
)
def test_filtering_stays_quick(filled: FamilySession, wanted: TransactionFilter) -> None:
    assert _timed(filled, wanted, page_size=50).total_count > 0
