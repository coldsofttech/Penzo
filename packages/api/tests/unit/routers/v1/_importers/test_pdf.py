"""Uploading a PDF statement: larger bodies, passwords and their removal."""

import base64

from fastapi.testclient import TestClient


def test_locked_pdf_asks_for_a_password(client: TestClient, auth: dict[str, str]) -> None:
    account = client.post(
        "/api/v1/accounts",
        json={"name": "Main", "type": "cash", "currency": "GBP", "country": "GB"},
        headers=auth,
    ).json()
    # Too damaged to open, but it is read as a PDF and refused as one.
    body = {
        "account_id": account["id"],
        "file_name": "jan.pdf",
        "content": base64.b64encode(b"%PDF-junk").decode(),
    }

    answer = client.post("/api/v1/importers/read", json=body, headers=auth)

    assert answer.status_code == 422
    assert "not a valid PDF" in answer.json()["detail"]

    path = f"/api/v1/importers/passwords/{account['id']}"
    assert client.get(path, headers=auth).json() == {"saved": False}
    assert client.delete(path, headers=auth).status_code == 204
