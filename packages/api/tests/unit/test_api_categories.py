from __future__ import annotations

from fastapi.testclient import TestClient

URL = "/api/v1/categories"
RULES = "/api/v1/category-rules"
MERCHANTS = "/api/v1/merchants"


def test_categories_merchants_and_rules(client: TestClient, auth: dict[str, str]) -> None:
    listed = {each["name"]: each["id"] for each in client.get(URL, headers=auth).json()}
    made = client.post(URL, headers=auth, json={"name": "Boats"})
    assert made.status_code == 201
    one = f"{URL}/{made.json()['id']}"
    assert client.post(URL, headers=auth, json={"name": "boats"}).status_code == 409
    assert client.patch(one, headers=auth, json={"name": "Sailing"}).json()["name"] == "Sailing"
    assert client.delete(f"{URL}/{listed['Transfers']}", headers=auth).status_code == 422
    assert client.delete(one, headers=auth).status_code == 204
    assert client.delete(one, headers=auth).status_code == 404

    body = {"name": "Corner Shop", "category_id": listed["Convenience"]}
    merchant = client.post(MERCHANTS, headers=auth, json=body).json()
    changes = {"category_id": listed["Beverages"]}
    changed = client.patch(f"{MERCHANTS}/{merchant['id']}", headers=auth, json=changes)
    assert changed.json()["category_id"] == listed["Beverages"]
    assert changed.json()["type"] is None

    one = f"{MERCHANTS}/{merchant['id']}"
    assert client.patch(one, headers=auth, json={"type": "shop"}).json()["type"] == "shop"
    assert client.patch(one, headers=auth, json={"name": "Corner"}).json()["type"] == "shop"
    assert client.patch(one, headers=auth, json={"type": None}).json()["type"] is None
    assert client.patch(one, headers=auth, json={"type": "castle"}).status_code == 422

    rule = {"category_id": listed["Beverages"], "text": "tesco", "max_amount": "5"}
    created = client.post(RULES, headers=auth, json=rule)
    assert created.status_code == 201
    asked = {"description": "TESCO STORES 12", "amount": "-3"}
    chosen = client.post(f"{RULES}/categorise", headers=auth, json=asked).json()
    assert (chosen["merchant"], chosen["category_id"]) == ("Tesco", listed["Beverages"])
    assert client.delete(f"{RULES}/{created.json()['id']}", headers=auth).status_code == 204
    assert client.get(f"{URL}/pending", headers=auth).json() == []
    assert client.get(f"{RULES}/pending", headers=auth).json() == []


def test_the_merchant_plan_gives_the_free_limit(client: TestClient, auth: dict[str, str]) -> None:
    response = client.get("/api/v1/merchants/plan", headers=auth)

    assert response.json() == {"custom_limit": 5, "keywords": False}
