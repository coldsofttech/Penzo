from typing import Any

from fastapi.testclient import TestClient


def test_links_are_locked_without_pro(client: TestClient, auth: dict[str, str]) -> None:
    account: dict[str, Any] = client.post(
        "/api/v1/accounts",
        json={"name": "Cash", "type": "cash", "currency": "GBP"},
        headers=auth,
    ).json()
    body = {"account_id": account["id"], "date": "2026-01-02", "amount_minor": 250}
    money = client.post("/api/v1/transactions", json=body, headers=auth).json()

    found = client.get("/api/v1/transactions/transfer-suggestions", headers=auth).json()

    assert found == {"available": False, "days": 3, "items": []}
    url = f"/api/v1/transactions/{money['id']}"
    candidates = client.get(f"{url}/refund-candidates", headers=auth).json()
    assert candidates == {"available": False, "items": []}
    query = {"account_id": account["id"], "amount_minor": 250, "date": "2026-01-02"}
    new = client.get("/api/v1/transactions/refund-candidates", params=query, headers=auth)
    assert new.json() == {"available": False, "items": []}
    assert client.get(f"{url}/refunds", headers=auth).json() == []
    linked = client.put(f"{url}/refund", json={"payment_id": money["id"]}, headers=auth)
    assert linked.status_code == 403
    days = client.put(
        "/api/v1/transactions/transfer-suggestions/days", json={"days": 5}, headers=auth
    )
    assert days.status_code == 403
