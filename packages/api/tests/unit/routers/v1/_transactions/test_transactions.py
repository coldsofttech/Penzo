from typing import Any

from fastapi.testclient import TestClient


def test_transactions_over_http(client: TestClient, auth: dict[str, str]) -> None:
    account: dict[str, Any] = client.post(
        "/api/v1/accounts",
        json={
            "name": "Cash",
            "type": "cash",
            "currency": "GBP",
            "opening_balance_minor": 1000,
            "opening_date": "2026-01-01",
        },
        headers=auth,
    ).json()
    body = {"account_id": account["id"], "date": "2026-01-02", "amount_minor": -250}

    added = client.post("/api/v1/transactions", json=body, headers=auth)

    assert added.status_code == 201
    url = f"/api/v1/transactions/{added.json()['id']}"
    changed = client.patch(url, json={"note": "Lunch"}, headers=auth)
    assert changed.json()["note"] == "Lunch"
    page = client.get("/api/v1/transactions?search=lunch", headers=auth).json()
    assert (page["total_count"], page["totals"][0]["net_minor"]) == (1, -250)
    held = client.get(f"/api/v1/accounts/{account['id']}", headers=auth).json()
    assert held["balance_minor"] == 750
    bulk = {"ids": [added.json()["id"]], "category_id": page["items"][0]["category_id"]}
    action = "/api/v1/addons/actions/transactions.set-category"
    assert client.post(action, json=bulk, headers=auth).status_code == 403
    spent = client.get("/api/v1/transactions/spending?date_from=2026-01-01", headers=auth).json()
    assert [(each["currency"], each["spent_minor"]) for each in spent] == [("GBP", 250)]
    of_one = f"/api/v1/transactions/spending?category_id={spent[0]['category_id']}"
    assert [each["spent_minor"] for each in client.get(of_one, headers=auth).json()] == [250]
    assert client.get("/api/v1/transactions/spending?category_id=none", headers=auth).json() == []
    assert client.get("/api/v1/transactions/spending?date_to=2025-12-31", headers=auth).json() == []
    [shop] = client.get("/api/v1/transactions/spending/merchants", headers=auth).json()
    of_shop = client.get(
        "/api/v1/transactions/spending", params={"merchant": shop["merchant"]}, headers=auth
    )
    assert [each["spent_minor"] for each in of_shop.json()] == [shop["spent_minor"]]
    money = "/api/v1/transactions/money"
    [flow] = client.get(f"{money}?by=account", headers=auth).json()
    assert (flow["label"], flow["money_in_minor"], flow["money_out_minor"]) == ("Cash", 0, 250)
    assert client.get(f"{money}?account_id={account['id']}", headers=auth).json() != []
    assert client.get(f"{money}?account_id=none", headers=auth).json() == []
    for pro_only in ("month", "merchant"):
        assert client.get(f"{money}?by={pro_only}", headers=auth).status_code == 403
    assert client.get("/api/v1/transactions/merchants", headers=auth).status_code == 200
    assert client.delete(url, headers=auth).status_code == 204
    assert client.get(url, headers=auth).status_code == 404


def test_a_transfer_between_currencies_over_http(client: TestClient, auth: dict[str, str]) -> None:
    ids = [
        client.post(
            "/api/v1/accounts",
            json={"name": name, "type": "cash", "currency": currency},
            headers=auth,
        ).json()["id"]
        for name, currency in (("Pounds", "GBP"), ("Rupees", "INR"))
    ]
    body = {
        "account_id": ids[0],
        "date": "2026-01-02",
        "amount_minor": -100_000,
        "transfer_account_id": ids[1],
        "transfer_rate": "105",
        "transfer_fee_minor": 500,
    }

    added = client.post("/api/v1/transactions", json=body, headers=auth).json()

    assert (added["transfer_amount_minor"], added["transfer_rate"]) == (10_447_500, "105")
    fee = client.get(f"/api/v1/transactions/{added['fee_id']}", headers=auth).json()
    assert (fee["amount_minor"], fee["fee_of_id"]) == (-500, added["id"])
    url = f"/api/v1/transactions/{added['id']}"
    changed = client.patch(url, json={"transfer_fee_minor": 0}, headers=auth).json()
    assert changed["transfer_fee_minor"] is None
    bad = client.patch(url, json={"transfer_fee_minor": -1}, headers=auth)
    assert bad.status_code == 422
