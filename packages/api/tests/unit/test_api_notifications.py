from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastapi.testclient import TestClient

URL = "/api/v1/notifications"


def test_notifications_are_listed_and_read(client: TestClient, auth: dict[str, str]) -> None:
    account = {
        "name": "Main",
        "type": "current",
        "country": "GB",
        "currency": "GBP",
        "institution": "Pen",
    }
    assert client.post("/api/v1/accounts", headers=auth, json=account).status_code == 201
    [first] = client.get(URL, headers=auth).json()
    assert (first["kind"], first["read"], first["resolved"]) == ("approval", False, False)

    assert client.post(f"{URL}/{first['id']}/read", headers=auth).status_code == 204
    assert client.post(f"{URL}/read", headers=auth).status_code == 204
    assert client.get(URL, headers=auth).json()[0]["read"] is True
