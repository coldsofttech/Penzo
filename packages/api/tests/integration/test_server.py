import httpx2

import penzo_api


def test_health(base_url: str) -> None:
    assert httpx2.get(f"{base_url}/health").json() == {"status": "ok"}


def test_ready_reports_version(base_url: str) -> None:
    assert httpx2.get(f"{base_url}/ready").json()["version"] == penzo_api.__version__


def test_families_and_avatars(base_url: str) -> None:
    assert httpx2.get(f"{base_url}/api/v1/families").status_code == 200
    assert "star" in httpx2.get(f"{base_url}/api/v1/avatars").json()


def test_security_headers(base_url: str) -> None:
    assert httpx2.get(f"{base_url}/health").headers["x-content-type-options"] == "nosniff"
