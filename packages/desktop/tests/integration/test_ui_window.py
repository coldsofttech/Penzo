"""Starts the real Cornea server (no window) against the built frontend. Windows only."""

import sys
from pathlib import Path

import httpx2
import pytest

from penzo_desktop._app import _build_shell

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(sys.platform != "win32", reason="Cornea Shell is Windows only"),
]

DIST = Path(__file__).parents[2] / "src" / "penzo_desktop" / "ui" / "dist"


@pytest.mark.skipif(not DIST.is_dir(), reason="build the frontend first: npm ci && npm run build")
def test_page_api_and_native_action_work_through_cornea() -> None:
    with _build_shell(window=False) as shell, httpx2.Client(follow_redirects=True) as client:
        page = client.get(shell.url)
        assert page.status_code == 200
        assert '<div id="root">' in page.text

        answer = client.get(f"{shell.base_url}/api/v1/avatars")
        assert "bird" in answer.json()

        info = client.post(
            f"{shell.base_url}/api/bridge/app_info",
            json={},
            headers={"Origin": shell.base_url},  # Cornea refuses a POST from any other origin
        )
        assert info.json()["result"]["name"]


@pytest.mark.skipif(not DIST.is_dir(), reason="build the frontend first: npm ci && npm run build")
def test_sign_in_and_profiles_work_through_cornea() -> None:
    """The family token and every method the page uses must pass Cornea's gate."""
    credentials = {"name": "Smith", "password": "password123456"}
    family = {**credentials, "admin_name": "Asha", "date_of_birth": "1990-01-01"}
    with _build_shell(window=False) as shell, httpx2.Client(follow_redirects=True) as client:
        client.get(shell.url)
        client.headers["Origin"] = shell.base_url
        api = f"{shell.base_url}/api/v1"

        assert client.post(f"{api}/families", json=family).status_code == 201
        token = client.post(f"{api}/families/login", json=credentials).json()["token"]
        client.headers["Authorization"] = f"Bearer {token}"
        region = client.put(f"{api}/session/tax-region", json={"tax_region": "IN"})
        member = {"name": "Ravi", "type": "adult", "date_of_birth": "1992-02-02"}
        made = client.post(f"{api}/profiles", json=member)
        one = f"{api}/profiles/{made.json()['id']}"

        assert region.status_code == 204
        assert client.patch(one, json={"avatar": "bird"}).json()["avatar"] == "bird"
        assert client.post(f"{one}/archive").status_code == 200
        assert client.delete(one).status_code == 204
        assert client.delete(f"{api}/session").status_code == 204
        signed_out = client.get(f"{api}/profiles")
        assert signed_out.status_code == 401
        assert signed_out.headers["WWW-Authenticate"] == "Bearer"
