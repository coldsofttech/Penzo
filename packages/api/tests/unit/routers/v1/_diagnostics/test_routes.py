from fastapi.testclient import TestClient


def test_needs_a_signed_in_family(client: TestClient) -> None:
    assert client.get("/api/v1/diagnostics").status_code == 401


def test_reports_without_personal_data(client: TestClient, auth: dict[str, str]) -> None:
    answer = client.get("/api/v1/diagnostics", headers=auth)
    assert answer.status_code == 200
    assert "Penzo: " in answer.json()["text"]
    assert "Smith" not in answer.json()["text"]


def test_closes_the_license_notice(client: TestClient, auth: dict[str, str]) -> None:
    answer = client.post("/api/v1/license/notice/dismiss", headers=auth)
    assert answer.status_code == 200
    assert answer.json()["notice"] is None
