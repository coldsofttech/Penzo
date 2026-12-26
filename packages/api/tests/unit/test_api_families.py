from collections.abc import Iterator
from typing import Any

import pytest
from fastapi import APIRouter, FastAPI
from fastapi.testclient import TestClient

from penzo_api.main import create_app
from penzo_api.routers import v1

PASSWORD = "password123456"  # noqa: S105 - test value
CREDENTIALS = {"name": "Smith", "password": PASSWORD}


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
    response = client.post("/api/v1/families/unlock", json=CREDENTIALS)
    assert response.status_code == 200
    return bearer(response.json()["token"])


def test_create_list_unlock_and_lock(client: TestClient, auth: dict[str, str]) -> None:
    assert [f["name"] for f in client.get("/api/v1/families").json()] == ["Smith"]
    session = client.get("/api/v1/session", headers=auth).json()
    assert (session["read_only"], session["tax_region"]) == (False, "UK")

    assert client.delete("/api/v1/session", headers=auth).status_code == 204
    assert client.get("/api/v1/session", headers=auth).status_code == 401
    assert client.get("/api/v1/profiles").headers["WWW-Authenticate"] == "Bearer"


def test_family_errors(client: TestClient, created: dict[str, Any]) -> None:
    again = client.post("/api/v1/families", json=CREDENTIALS)
    second = client.post("/api/v1/families", json={**CREDENTIALS, "name": "Jones"})
    wrong = client.post("/api/v1/families/unlock", json={**CREDENTIALS, "password": "no"})

    assert (again.status_code, second.status_code, wrong.status_code) == (409, 403, 401)
    for _ in range(4):
        client.post("/api/v1/families/unlock", json={**CREDENTIALS, "password": "no"})
    locked = client.post("/api/v1/families/unlock", json=CREDENTIALS)
    assert locked.status_code == 429
    assert int(locked.headers["Retry-After"]) > 0


def test_recovery_and_password_change(
    client: TestClient, created: dict[str, Any], auth: dict[str, str]
) -> None:
    key = {"name": "Smith", "recovery_key": created["recovery_key"]}
    assert client.post("/api/v1/families/recovery-key/check", json=key).json() == {"valid": True}

    reset = client.post("/api/v1/families/recover", json={**key, "new_password": "b" * 12})
    assert reset.status_code == 204
    assert client.get("/api/v1/session", headers=auth).status_code == 401

    login = client.post("/api/v1/families/unlock", json={**CREDENTIALS, "password": "b" * 12})
    auth = bearer(login.json()["token"])
    changed = client.post(
        "/api/v1/session/password",
        headers=auth,
        json={"current_password": "b" * 12, "new_password": "c" * 12},
    )
    assert changed.status_code == 204
    assert client.get("/api/v1/session", headers=auth).status_code == 200

    replaced = client.post(
        "/api/v1/session/recovery-key", headers=auth, json={"password": "c" * 12}
    )
    assert replaced.json()["recovery_key"] != created["recovery_key"]
    assert client.post("/api/v1/session/primary", headers=auth).status_code == 204
    region = client.put("/api/v1/session/tax-region", headers=auth, json={"tax_region": "IN"})
    assert region.status_code == 204


def test_profile_lifecycle(client: TestClient, auth: dict[str, str]) -> None:
    url = "/api/v1/profiles"
    body = {"name": "Asha", "type": "adult", "date_of_birth": "1990-05-17"}
    made = client.post(url, headers=auth, json=body)
    assert made.status_code == 201
    one = f"{url}/{made.json()['id']}"

    patched = client.patch(one, headers=auth, json={"avatar": "owl", "date_of_birth": None})
    assert (patched.json()["avatar"], patched.json()["date_of_birth"]) == ("owl", None)
    assert client.get(f"{one}/age?on=2030-01-01", headers=auth).json() == {"age": None}
    assert client.post(f"{one}/archive", headers=auth).json()["archived_at"]
    assert client.get(url, headers=auth).json() == []
    assert client.post(f"{one}/unarchive", headers=auth).json()["archived_at"] is None
    assert client.get(f"{url}/due-for-adulthood", headers=auth).json() == []
    assert client.post(f"{one}/convert-to-adult", headers=auth).status_code == 422
    assert client.delete(one, headers=auth).status_code == 204
    assert client.get(one, headers=auth).status_code == 404


def test_profile_errors(client: TestClient, auth: dict[str, str]) -> None:
    url = "/api/v1/profiles"
    client.post(url, headers=auth, json={"name": "A", "type": "adult"})
    duplicate = client.post(url, headers=auth, json={"name": "a", "type": "adult"})
    client.post(url, headers=auth, json={"name": "B", "type": "adult"})
    third = client.post(url, headers=auth, json={"name": "C", "type": "adult"})

    assert (duplicate.status_code, third.status_code) == (409, 403)
    assert client.get(f"{url}/not-a-uuid", headers=auth).status_code == 422


@pytest.mark.parametrize("embedded", [False, True])
def test_invalid_requests_never_echo_what_was_sent(embedded: bool) -> None:
    """Cornea mounts the routes on its own app, without this package's error handlers."""
    if embedded:
        app = FastAPI()
        mounted = APIRouter(prefix="/v1")
        mounted.include_router(v1.router)
        app.include_router(mounted, prefix="/api")
    else:
        app = create_app()

    response = TestClient(app).post(
        "/api/v1/families", json={"name": 5, "password": "TOP-SECRET-VALUE" * 200}
    )

    assert response.status_code == 422
    assert "TOP-SECRET-VALUE" not in response.text
    assert response.json()["errors"]
