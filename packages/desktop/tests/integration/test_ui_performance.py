"""Signing in to a family with 100,000 transactions fills Home in time (Windows only).

Times the desktop app's server answering the sign-in and everything a new profile's Home asks for.
The requests run one after another, and drawing the page is not timed.
"""

# ruff: noqa: S105 - made-up password for the test family

from __future__ import annotations

import os
import sys
import time
from datetime import date, timedelta
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest

if TYPE_CHECKING:
    from penzo.families import FamilySession

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(sys.platform != "win32", reason="Cornea Shell is Windows only"),
]

_DIST = Path(__file__).parents[2] / "src" / "penzo_desktop" / "ui" / "dist"
_COUNT = 100_000
_PASSWORD = "password123456"
# The target is for a typical laptop. CI runners are slower, so they get twice as long.
_HOME_SECONDS = 6.0 if os.environ.get("CI") else 3.0
_REQUEST_SECONDS = 4.0 if os.environ.get("CI") else 2.0
# What Home asks for with the widgets a new profile shows.
_HOME_REQUESTS = (
    "accounts?include_closed=true",
    "transactions/money",
    "transactions/spending",
    "transactions?page=1&page_size=5&sort=date",
    "license",
    "license/usage",
    "getting-started",
)


def _fill(session: FamilySession) -> None:
    """Write the rows straight to the vault: importing them is not what is timed."""
    from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow, _TxnRow
    from penzo.data._helpers import new_id, utc_now
    from sqlalchemy import insert

    account = session.accounts.create("Main", "current", "GBP", institution="Example", country="GB")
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


@pytest.fixture
def _large_family(tmp_path: Path) -> None:
    import penzo

    with penzo.client(tmp_path / "data") as client:
        client.families.create("Smith", _PASSWORD, "Admin", date(1990, 1, 1))
        with client.families.login("Smith", _PASSWORD) as session:
            _fill(session)


@pytest.mark.skipif(not _DIST.is_dir(), reason="build the frontend first: npm ci && npm run build")
@pytest.mark.usefixtures("_large_family")
def test_sign_in_to_home_is_quick_for_a_large_family() -> None:
    import httpx2

    from penzo_desktop._app import _build_shell

    taken: dict[str, float] = {}
    with _build_shell(window=False) as shell, httpx2.Client(follow_redirects=True) as client:
        client.get(shell.url)
        client.headers["Origin"] = shell.base_url
        api = f"{shell.base_url}/api/v1"

        def _timed(label: str, method: str, path: str, **sent: Any) -> Any:
            started = time.perf_counter()
            answer = client.request(method, f"{api}/{path}", timeout=60, **sent)
            taken[label] = time.perf_counter() - started
            assert answer.status_code == 200, f"{label}: {answer.status_code} {answer.text}"
            return answer.json()

        credentials = {"name": "Smith", "password": _PASSWORD}
        token = _timed("sign in", "POST", "families/login", json=credentials)["token"]
        client.headers["Authorization"] = f"Bearer {token}"
        for path in _HOME_REQUESTS:
            _timed(path, "GET", path)

    total = sum(taken.values())
    report = "\n".join(f"{seconds:6.2f}s  {label}" for label, seconds in taken.items())
    print(f"{report}\n{total:6.2f}s  total (target {_HOME_SECONDS:g}s)")  # noqa: T201
    assert max(taken.values()) < _REQUEST_SECONDS, f"a request was too slow:\n{report}"
    assert total < _HOME_SECONDS, f"Home took {total:.2f}s:\n{report}"
