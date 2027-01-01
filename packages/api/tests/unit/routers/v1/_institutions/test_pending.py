from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastapi.testclient import TestClient

PENDING = "/api/v1/institutions/pending"


def test_admin_reviews_typed_names(client: TestClient, auth: dict[str, str]) -> None:
    for kind, typed in (("current", "Pen"), ("savings", "Jar"), ("credit", "Monso")):
        account = {
            "name": typed,
            "type": kind,
            "country": "GB",
            "currency": "GBP",
            "institution": typed,
        }
        assert client.post("/api/v1/accounts", headers=auth, json=account).status_code == 201

    def post(action: str, body: dict[str, str]) -> int:
        return client.post(f"{PENDING}/{action}", headers=auth, json=body).status_code

    assert {each["name"] for each in client.get(PENDING, headers=auth).json()} == {
        "Pen",
        "Jar",
        "Monso",
    }
    mine = client.get(PENDING, headers=auth).json()[0]
    assert mine["profiles"] == [mine["own_profile"]]
    assert post("approve", {"pending": "Pen", "name": "Pen Bank", "kind": "bank"}) == 201
    assert post("merge", {"pending": "Monso", "into": "Monzo"}) == 204
    assert post("dismiss", {"pending": "Jar"}) == 204
    assert post("dismiss", {"pending": "Jar"}) >= 400
    assert client.get(PENDING, headers=auth).json() == []
