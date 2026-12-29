import base64
import threading
import time
from typing import Any

from fastapi.testclient import TestClient

from penzo_api.routers.v1._importers._jobs import (
    _Jobs,
)

URL = "/api/v1/importers/jobs"


def _finished(client: TestClient, auth: dict[str, str], job: dict[str, Any]) -> dict[str, Any]:
    for _ in range(500):
        if job["state"] != "running":
            return job
        time.sleep(0.01)
        job = client.get(f"{URL}/{job['id']}", headers=auth).json()
    raise AssertionError("The job did not finish.")


def test_read_then_save_as_jobs(client: TestClient, auth: dict[str, str]) -> None:
    account = client.post(
        "/api/v1/accounts",
        headers=auth,
        json={"name": "Cash", "type": "cash", "currency": "GBP", "country": "GB"},
    ).json()["id"]
    text = "Date,Description,Amount\n02/01/2026,Shop,-4.00\n"
    body = {
        "account_id": account,
        "file_name": "jan.csv",
        "content": base64.b64encode(text.encode()).decode(),
    }

    started = client.post(f"{URL}/read", headers=auth, json=body)
    assert started.status_code == 202
    staged = _finished(client, auth, started.json())["result"]
    commit = {key: staged[key] for key in ("file_name", "file_sha256", "rows")}
    commit["account_id"] = account
    saved = _finished(client, auth, client.post(f"{URL}/commit", headers=auth, json=commit).json())

    assert (saved["state"], saved["done"], saved["total"]) == ("done", 1, 1)
    assert saved["result"]["saved"] == 1
    empty = commit | {"rows": []}
    failed = _finished(client, auth, client.post(f"{URL}/commit", headers=auth, json=empty).json())
    assert (failed["state"], failed["error"]) == ("failed", "There are no rows to save.")
    assert client.get(f"{URL}/unknown", headers=auth).status_code == 404
    assert client.delete(f"{URL}/unknown", headers=auth).status_code == 404


class _Session:
    logged_out = False


def test_one_job_at_a_time_and_cancel() -> None:
    from penzo.importers import ImportCancelledError

    release = threading.Event()

    def _work(job: Any) -> Any:
        release.wait(5)
        if job._cancelled():
            raise ImportCancelledError("Cancelled.")

    jobs = _Jobs()
    job = jobs._start("token", _Session(), _work)  # type: ignore[arg-type]
    assert job is not None
    assert jobs._start("token", _Session(), _work) is None  # type: ignore[arg-type]
    assert jobs._get("other", job.id) is None
    job._cancel()
    release.set()
    for _ in range(500):
        if job.state != "running":
            break
        time.sleep(0.01)
    assert job.state == "cancelled"
