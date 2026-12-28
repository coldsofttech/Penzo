import base64

from fastapi.testclient import TestClient

URL = "/api/v1/importers"


def _content(text: str) -> str:
    return base64.b64encode(text.encode()).decode()


def test_read_then_save(client: TestClient, auth: dict[str, str]) -> None:
    account = client.post(
        "/api/v1/accounts",
        headers=auth,
        json={"name": "Cash", "type": "cash", "currency": "GBP", "country": "GB"},
    ).json()["id"]
    body = {
        "account_id": account,
        "file_name": "jan.csv",
        "content": _content("Date,Description,Amount\n02/01/2026,Shop,-4.00\n"),
    }

    assert client.get(f"{URL}/options", headers=auth).json() == {"several_files": False}
    staged = client.post(f"{URL}/read", headers=auth, json=body).json()
    assert (staged["rows"][0]["amount_minor"], staged["exponent"]) == (-400, 2)
    saved = client.post(
        f"{URL}/commit",
        headers=auth,
        json={key: staged[key] for key in ("file_name", "file_sha256", "rows")}
        | {"account_id": account},
    ).json()
    assert saved["saved"] == 1
    assert saved["balance_check"]["status"] == "locked"
    checked = client.post(f"{URL}/balance-check", headers=auth, json={"rows": staged["rows"]})
    assert checked.json() == {"status": "locked", "line": None, "difference_minor": None}

    unknown = body | {"content": _content("A,B\n1,2\n")}
    answer = client.post(f"{URL}/read", headers=auth, json=unknown).json()
    assert (answer["mapping"], answer["columns"]) == (None, ["A", "B"])
    bad = body | {"content": "not base64!"}
    assert client.post(f"{URL}/read", headers=auth, json=bad).status_code == 422


def test_formats_are_saved_listed_and_deleted(client: TestClient, auth: dict[str, str]) -> None:
    account = client.post(
        "/api/v1/accounts",
        headers=auth,
        json={"name": "Cash", "type": "cash", "currency": "GBP", "country": "GB"},
    ).json()["id"]
    mapping = {"date": "Date", "description": "Name", "amount": "Value"}
    body = {"account_id": account, "name": "CSV", "columns": list(mapping.values())}

    saved = client.post(f"{URL}/formats", headers=auth, json=body | {"mapping": mapping}).json()
    listed = client.get(f"{URL}/formats", headers=auth, params={"account_id": account}).json()

    assert (listed["can_save"], listed["formats"]) == (True, [saved])
    url = f"{URL}/formats/{saved['id']}"
    assert client.delete(url, headers=auth).status_code == 204
    assert client.delete(url, headers=auth).status_code >= 400
