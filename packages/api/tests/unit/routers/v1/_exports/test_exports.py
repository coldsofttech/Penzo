import base64

from fastapi.testclient import TestClient


def test_exports_over_http(client: TestClient, auth: dict[str, str]) -> None:
    made = client.post("/api/v1/exports/transactions", json={}, headers=auth)

    assert made.status_code == 200
    head = base64.b64decode(made.json()["data"]).decode("utf-8-sig")
    assert head.startswith("Date,Merchant,Description,")
    refused = {"filters": {"surprise": "x"}}
    assert (
        client.post("/api/v1/exports/transactions", json=refused, headers=auth).status_code == 422
    )
    bundle = client.post("/api/v1/exports/family", headers=auth)
    assert bundle.json()["media_type"] == "application/zip"
    asked = client.post("/api/v1/exports/family?file_format=json", headers=auth)
    assert asked.status_code == 200
    other = client.post("/api/v1/exports/family?file_format=xml", headers=auth)
    assert other.status_code == 422
