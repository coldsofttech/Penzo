import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from penzo_desktop._remote._gateway import _Gateway
from penzo_desktop._remote._pairing import _Pairing
from penzo_desktop._remote._throttle import _Throttle

HOST = "penzo.test"


def client(pairing: _Pairing | None = None) -> TestClient:
    app = FastAPI()

    @app.get("/")
    def page() -> str:
        return "app"

    @app.post("/api/v1/families/login", status_code=401)
    def login() -> None:
        return None

    @app.post("/api/v1/families/recovery-key/check")
    def check() -> dict[str, bool]:
        return {"valid": False}

    @app.post("/api/bridge/{name}")
    def bridge(name: str) -> str:
        return name

    app.add_middleware(_Gateway, allowed_hosts={HOST}, pairing=pairing)
    return TestClient(app, base_url=f"https://{HOST}", follow_redirects=False)


def test_unknown_host_is_refused() -> None:
    assert client().get("/", headers={"host": "other.test"}).status_code == 403


@pytest.mark.parametrize("path", ["/api/window/close", "/api/bridge/open_files"])
def test_the_computers_window_and_other_actions_are_out_of_reach(path: str) -> None:
    assert client().post(path).status_code == 403


def test_own_actions_are_allowed() -> None:
    assert client().post("/api/bridge/get_theme").status_code == 200


def test_large_requests_are_refused() -> None:
    assert client().post("/api/bridge/get_theme", content=b"x" * 1_048_577).status_code == 413


@pytest.mark.parametrize("path", ["/api/v1/families/login", "/api/v1/families/recovery-key/check"])
def test_repeated_failures_are_slowed_down(path: str) -> None:
    device = client()
    for _ in range(10):
        assert device.post(path).status_code != 429

    assert device.post(path).status_code == 429


def test_unpaired_devices_only_see_the_pairing_page() -> None:
    device = client(_Pairing())

    assert device.get("/").headers["location"] == "/pair"
    assert device.post("/api/v1/families/login").status_code == 401
    assert "Pair this device" in device.get("/pair").text


def test_the_code_pairs_any_number_of_devices() -> None:
    pairing = _Pairing()
    for _ in range(2):
        device = client(pairing)
        answer = device.get(f"/pair?code={pairing._code.lower()}")

        assert answer.status_code == 303
        assert "Secure; HttpOnly" in answer.headers["set-cookie"]
        assert device.get("/").status_code == 200


def test_wrong_codes_are_refused_then_blocked() -> None:
    pairing = _Pairing()
    device = client(pairing)
    for _ in range(10):
        assert device.get("/pair?code=nope").status_code == 403

    assert device.get(f"/pair?code={pairing._code}").status_code == 429


def test_failures_are_forgotten_after_a_while() -> None:
    now = [0.0]
    throttle = _Throttle(clock=lambda: now[0])
    for _ in range(10):
        throttle._failed()
    assert throttle._blocked()

    now[0] = 301.0

    assert not throttle._blocked()
