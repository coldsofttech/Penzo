import time
from pathlib import Path
from typing import Any, cast

from fastapi import APIRouter, FastAPI
from fastapi.testclient import TestClient

from penzo_api import create_export_router


def _mount(client: TestClient, router: APIRouter) -> None:
    cast("FastAPI", client.app).include_router(router)


def _finished(client: TestClient, auth: dict[str, str], job_id: str) -> dict[str, Any]:
    for _ in range(100):
        found: dict[str, Any] = client.get(f"/v1/exports/jobs/{job_id}", headers=auth).json()
        if found["state"] != "running":
            return found
        time.sleep(0.05)
    raise AssertionError("The export never finished.")


def test_writes_the_export_where_the_person_chose(
    client: TestClient, auth: dict[str, str], tmp_path: Path
) -> None:
    folder = tmp_path / "saved"
    folder.mkdir()
    _mount(client, create_export_router(lambda _r, name: str(folder / name)))

    started = client.post("/v1/exports/jobs", json={"kind": "csv"}, headers=auth).json()

    assert _finished(client, auth, started["id"])["state"] == "done"
    made = folder / started["file_name"]
    assert made.read_bytes().decode("utf-8-sig").startswith("Date,")
    assert list(folder.iterdir()) == [made]
    told = client.get("/api/v1/notifications", headers=auth)
    assert "Export complete" in told.text
    assert client.get(f"/v1/exports/jobs/{started['id']}").status_code == 401


def test_says_when_the_file_cannot_be_written(
    client: TestClient, auth: dict[str, str], tmp_path: Path
) -> None:
    gone = tmp_path / "missing" / "money.csv"
    _mount(client, create_export_router(lambda _r, _n: str(gone)))

    started = client.post("/v1/exports/jobs", json={"kind": "csv"}, headers=auth).json()

    assert "could not be saved" in _finished(client, auth, started["id"])["error"]


def test_nothing_starts_when_cancelled_or_without_a_window(
    client: TestClient, auth: dict[str, str]
) -> None:
    answers: list[str | None] = [None]

    def choose(_request: object, _name: str) -> str | None:
        if not answers:
            raise LookupError
        return answers.pop()

    _mount(client, create_export_router(choose))
    ask = {"kind": "family", "options": {"file_format": "json"}}

    cancelled = client.post("/v1/exports/jobs", json=ask, headers=auth).json()
    no_window = client.post("/v1/exports/jobs", json=ask, headers=auth).json()

    assert (cancelled["available"], cancelled["id"]) == (True, None)
    assert no_window["available"] is False
    refused = {"kind": "csv", "options": {"path": "x"}}
    assert client.post("/v1/exports/jobs", json=refused, headers=auth).status_code == 422
