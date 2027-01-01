"""The log settings routes, and what a request leaves in the log."""

from __future__ import annotations

from typing import TYPE_CHECKING

from penzo_api.config import get_settings

if TYPE_CHECKING:
    from fastapi.testclient import TestClient

_URL = "/api/v1/log-settings"


def test_an_admin_changes_the_settings(client: TestClient, auth: dict[str, str]) -> None:
    wanted = {"mode": "debug", "keep_days": 7, "max_mb": 10}

    assert client.get(_URL, headers=auth).json()["mode"] == "normal"
    assert client.put(_URL, headers=auth, json=wanted).status_code == 200
    assert client.get(_URL, headers=auth).json() == wanted
    assert client.put(_URL, headers=auth, json={**wanted, "max_mb": 0}).status_code == 422


def test_signing_in_is_needed(client: TestClient) -> None:
    assert client.get(_URL).status_code == 401


def test_a_request_is_logged_without_its_query(client: TestClient, auth: dict[str, str]) -> None:
    client.get("/api/v1/transactions?merchant=Zebra&search=Giraffe", headers=auth)

    folder = get_settings().data_dir
    assert folder is not None
    written = "".join(path.read_text("utf-8") for path in (folder / "logs").glob("*.log"))

    assert "/transactions" in written
    assert "Zebra" not in written
    assert "Giraffe" not in written
    assert "password123456" not in written
