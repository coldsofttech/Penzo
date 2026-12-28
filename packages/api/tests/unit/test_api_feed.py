from fastapi.testclient import TestClient

from penzo_api.main import create_app


def test_feed_needs_a_signed_in_family() -> None:
    with TestClient(create_app()) as client:
        assert client.get("/api/v1/feed").status_code == 401
        assert client.post("/api/v1/feed/install").status_code == 401
