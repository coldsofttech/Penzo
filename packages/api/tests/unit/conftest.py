from collections.abc import Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient

from penzo_api.main import create_app

PASSWORD = "password123456"  # noqa: S105 - test value
CREDENTIALS = {
    "name": "Smith",
    "password": PASSWORD,
    "admin_name": "Admin",
    "date_of_birth": "1990-01-01",
}


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(create_app()) as test_client:
        yield test_client


def bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def created(client: TestClient) -> dict[str, Any]:
    response = client.post("/api/v1/families", json=CREDENTIALS)
    assert response.status_code == 201
    body: dict[str, Any] = response.json()
    return body


@pytest.fixture
def auth(client: TestClient, created: dict[str, Any]) -> dict[str, str]:
    response = client.post("/api/v1/families/login", json=CREDENTIALS)
    assert response.status_code == 200
    return bearer(response.json()["token"])
