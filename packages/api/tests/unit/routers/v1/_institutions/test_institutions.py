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
    assert client.delete(one, headers=auth).status_code == 204
    kept = client.get("/api/v1/accounts", headers=auth).json()[0]["institution"]
    assert kept == "Lloyds/Halifax"
    assert client.delete(one, headers=auth).status_code == 404


def test_shipped_institutions_report_their_countries(
    client: TestClient, auth: dict[str, str]
) -> None:
    listed = {each["name"]: each for each in client.get(URL, headers=auth).json()}
    assert listed["NatWest"]["countries"] == ["GB"]
    assert listed["SBI"]["countries"] == ["IN"]
    assert listed["Capital One"]["countries"] == ["GB", "US"]


def test_free_plan_limits(client: TestClient, auth: dict[str, str]) -> None:
    assert client.get(f"{URL}/plan", headers=auth).json() == {"custom_limit": 5}
