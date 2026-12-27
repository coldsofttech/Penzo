from fastapi.testclient import TestClient


def test_needs_a_signed_in_family(client: TestClient) -> None:
    assert client.get("/api/v1/license").status_code == 401


def test_without_addons(client: TestClient, auth: dict[str, str]) -> None:
    status = client.get("/api/v1/license", headers=auth)
    assert status.status_code == 200
    assert status.json()["addons_installed"] is False
    refused = client.put("/api/v1/license", json={"key": "anything"}, headers=auth)
    assert refused.status_code == 409
