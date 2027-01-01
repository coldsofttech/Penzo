"""The list at 100,000 transactions (PZ-TXN-08)."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, Any

import pytest

from penzo.transactions import TransactionFilter

if TYPE_CHECKING:
    from collections.abc import Callable

    from penzo.families import FamilySession

pytestmark = pytest.mark.integration

_COUNT = 100_000
_QUERY_SECONDS = 2.0
_SORT_SECONDS = 2.5
_SEARCH_SECONDS = 2.0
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


def _timed(
    within: Callable[..., Any],
    session: FamilySession,
    wanted: TransactionFilter | None = None,
    **page: Any,
) -> Any:
    label = f"list {page} {wanted or ''}"
    seconds = _QUERY_SECONDS
    if "sort" in page:
        seconds = _SORT_SECONDS
    if wanted and wanted.search:
        seconds = _SEARCH_SECONDS
    return within(seconds, lambda: session.transactions.list(wanted, **page), label)


def test_pages_stay_quick(filled: FamilySession, within: Callable[..., Any]) -> None:
    for number in (1, 1000, 2000):
        found = _timed(within, filled, page=number, page_size=50)
        assert (found.total_count, len(found.items)) == (_COUNT, 50)


@pytest.mark.parametrize("sort", _SORTS)
def test_sorting_stays_quick(filled: FamilySession, within: Callable[..., Any], sort: str) -> None:
    assert len(_timed(within, filled, sort=sort, page_size=50).items) == 50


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
def test_filtering_stays_quick(
    filled: FamilySession, within: Callable[..., Any], wanted: TransactionFilter
) -> None:
    assert _timed(within, filled, wanted, page_size=50).total_count > 0
