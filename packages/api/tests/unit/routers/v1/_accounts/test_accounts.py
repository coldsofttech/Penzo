from fastapi.testclient import TestClient

URL = "/api/v1/accounts"


def test_account_lifecycle(client: TestClient, auth: dict[str, str]) -> None:
    body = {
        "name": "Main",
        "type": "current",
        "country": "GB",
        "currency": "GBP",
        "institution": "Acme",
    }
    made = client.post(URL, headers=auth, json=body)
    assert made.status_code == 201
    one = f"{URL}/{made.json()['id']}"

    assert client.post(URL, headers=auth, json=body).status_code == 403
    room = client.get(f"{URL}/availability", headers=auth).json()
    assert (room["current"], room["cash"]) == (False, True)
    assert client.patch(one, headers=auth, json={"institution": None}).status_code == 422
    changed = client.patch(
        one, headers=auth, json={"institution": None, "type": "other", "country": "GB"}
    ).json()
    assert (changed["institution"], changed["type"]) == (None, "other")
    assert client.get(f"{one}/contents", headers=auth).json() == {
        "statements": 0,
        "transactions": 0,
    }

    assert client.post(f"{one}/close", headers=auth).json()["closed_at"]
    assert client.get(URL, headers=auth).json() == []
    assert client.post(f"{one}/reopen", headers=auth).json()["closed_at"] is None
    assert client.delete(one, headers=auth).status_code == 204
    assert client.get(one, headers=auth).status_code == 404


def test_account_errors_and_currencies(client: TestClient, auth: dict[str, str]) -> None:
    bad = {"name": "Main", "type": "current", "country": "GB", "currency": "ZZZ"}

    assert client.post(URL, headers=auth, json=bad).status_code == 422
    assert client.get(URL).status_code == 401
    assert "GBP" in client.get("/api/v1/currencies", headers=auth).json()


def test_account_numbers(client: TestClient, auth: dict[str, str]) -> None:
    body = {
        "name": "Main",
        "type": "current",
        "country": "GB",
        "currency": "GBP",
        "institution": "Acme",
        "sort_code": "04-00-04",
        "account_number": "12345678",
    }
    made = client.post(URL, headers=auth, json=body).json()
    assert (made["sort_code"], made["account_number"]) == ("040004", "12345678")

    one = f"{URL}/{made['id']}"
    cleared = client.patch(one, headers=auth, json={"sort_code": None}).json()
    assert (cleared["sort_code"], cleared["account_number"]) == (None, "12345678")
    assert client.patch(one, headers=auth, json={"ifsc": "HDFC0001234"}).status_code == 422


def test_identifier_rules_are_served(client: TestClient) -> None:
    rules = client.get("/api/v1/accounts/identifier-rules").json()
    assert rules["identifiers"]["sort_code"]["country"] == "GB"
    assert rules["countries"]["DE"]["iban"] == 22


def test_admin_can_list_everyones_accounts(client: TestClient, auth: dict[str, str]) -> None:
    made = client.post(URL, headers=auth, json={"name": "Pot", "type": "cash", "currency": "GBP"})

    [seen] = client.get(f"{URL}?everyone=true", headers=auth).json()
    assert seen["profile_id"] == made.json()["profile_id"]
