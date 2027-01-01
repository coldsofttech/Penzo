"""A family with 100,000 transactions, opened with the real key derivation settings."""

from __future__ import annotations

import time
from datetime import date, timedelta
from typing import TYPE_CHECKING, Any

import pytest

import penzo

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator
    from pathlib import Path

    from penzo.accounts import Account
    from penzo.families import FamilySession

_COUNT = 100_000


@pytest.fixture
def c(tmp_path: Path) -> Iterator[penzo.Client]:
    with penzo.client(tmp_path / "data") as client:
        yield client


@pytest.fixture
def session(c: penzo.Client) -> Iterator[FamilySession]:
    c.families.create("Smith", "password123456", "Admin", date(1990, 1, 1))
    with c.families.login("Smith", "password123456") as logged_in:
        yield logged_in


@pytest.fixture
def account(session: FamilySession) -> Account:
    return session.accounts.create("Main", "current", "GBP", institution="Example", country="GB")


@pytest.fixture
def filled(session: FamilySession, account: Account) -> FamilySession:
    """Write the rows straight to the vault: importing them is not what is timed."""
    from sqlalchemy import insert

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow, _TxnRow
    from penzo.data._helpers import new_id, utc_now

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


@pytest.fixture
def within() -> Callable[..., Any]:
    """Run a call, and fail when it takes longer than its target."""

    def _within(seconds: float, call: Callable[[], Any], label: str) -> Any:
        started = time.perf_counter()
        result = call()
        taken = time.perf_counter() - started
        print(f"{label}: {taken:.2f}s (target {seconds:g}s)")  # noqa: T201
        assert taken < seconds, f"{label} took {taken:.2f}s, over the {seconds:g}s target"
        return result

    return _within
