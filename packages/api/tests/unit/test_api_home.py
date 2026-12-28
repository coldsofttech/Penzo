from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastapi.testclient import TestClient


def test_first_steps_and_plan_usage(client: TestClient, auth: dict[str, str]) -> None:
    found = client.get("/api/v1/getting-started", headers=auth).json()
    assert found["finished"] is False
    assert [step["key"] for step in found["steps"]] == [
        "profiles",
        "account",
        "transaction",
        "review",
    ]

    usage = client.get("/api/v1/license/usage", headers=auth).json()
    assert {"key": "adults", "used": 1, "limit": 2} in usage


def test_transfers_and_the_pro_only_views(client: TestClient, auth: dict[str, str]) -> None:
    found = client.get("/api/v1/transactions/transfers", headers=auth)
    assert found.json() == {"items": [], "totals": [], "routes": []}

    for path in ("/api/v1/transactions/transfers?by=route", "/api/v1/accounts/balance-trend"):
        refused = client.get(path, headers=auth)
        assert refused.status_code == 403
        assert "Pro" in refused.text
