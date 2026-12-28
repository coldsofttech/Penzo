from pathlib import Path

import pytest
from fastapi.testclient import TestClient


class _Sample:
    """An add-on with a screen, a licensed add-on may have."""

    class license:
        class kit:
            class spec:
                id = "sample"

    folder: Path

    def ui(self) -> dict[str, object]:
        return {"contract": 1, "folder": str(self.folder), "script": "index.js", "slots": ["money"]}


@pytest.fixture(autouse=True)
def sample(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "index.js").write_text("export const contract = 1;")
    (tmp_path / "secret.py").write_text("")
    _Sample.folder = tmp_path
    monkeypatch.setattr("penzo.addons._discover._load_addons", lambda host: [_Sample()])


def test_lists_screens_to_a_signed_in_family(client: TestClient, auth: dict[str, str]) -> None:
    assert client.get("/api/v1/addons/ui").status_code == 401
    listed = client.get("/api/v1/addons/ui", headers=auth)
    assert listed.json()["items"] == [
        {"name": "sample", "script": "index.js", "style": "", "slots": ["money"]}
    ]


def test_serves_only_the_scripts_of_a_screen(client: TestClient, auth: dict[str, str]) -> None:
    key = {name: value for name, value in auth.items() if name != "Authorization"}
    script = client.get("/api/v1/addons/sample/files/index.js", headers=key)
    assert script.status_code == 200
    assert script.headers["content-type"].startswith("text/javascript")
    for path in ("sample/files/secret.py", "sample/files/..%2Findex.js", "no/files/index.js"):
        assert client.get(f"/api/v1/addons/{path}", headers=key).status_code == 404
