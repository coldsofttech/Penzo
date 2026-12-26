from __future__ import annotations

from fastapi.testclient import TestClient

URL = "/api/v1/institutions"


def test_admin_manages_custom_institutions(client: TestClient, auth: dict[str, str]) -> None:
    body = {"name": "Lloyds/Halifax", "kind": "bank", "country": "GB"}
    made = client.post(URL, headers=auth, json=body)
    assert made.status_code == 201
    assert (made.json()["custom"], made.json()["country"]) == (True, "GB")
    one = f"{URL}/{made.json()['id']}"

    assert client.post(URL, headers=auth, json=body).status_code == 409
    assert client.post(URL, headers=auth, json=body | {"name": "hsbc"}).status_code == 409
    assert client.patch(one, headers=auth, json={"country": None}).json()["country"] is None
    assert any(
        p["name"] == "HSBC" and not p["custom"] for p in client.get(URL, headers=auth).json()
    )

    account = {
        "name": "Main",
        "type": "current",
        "country": "GB",
        "currency": "GBP",
        "institution": "Lloyds/Halifax",
    }
    assert client.post("/api/v1/accounts", headers=auth, json=account).status_code == 201
    split = {"into": ["Lloyds", "Halifax"], "default": "Halifax"}
    assert client.post(f"{one}/split", headers=auth, json=split).status_code == 204
    assert client.get("/api/v1/accounts", headers=auth).json()[0]["institution"] == "Halifax"
    assert client.delete(one, headers=auth).status_code == 404
