from collections.abc import Iterator
from pathlib import Path

import pytest

from penzo_api._state import logout_all
from penzo_api.config import get_settings


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Mark every test in an ``integration`` folder as an integration test."""
    for item in items:
        if "integration" in item.path.parts:
            item.add_marker(pytest.mark.integration)


@pytest.fixture(autouse=True)
def _fresh_state(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[None]:
    """Give every test new settings and an empty data folder, with no API key needed."""
    from penzo._crypto import _kdf

    monkeypatch.setattr(_kdf, "_TIME", 1)
    monkeypatch.setattr(_kdf, "_MEMORY_KIB", 8 * 1024)
    monkeypatch.setattr(_kdf, "_LANES", 1)
    monkeypatch.setattr(_kdf, "_TARGET_SECONDS", 0.0)
    monkeypatch.setenv("PENZO_API_AUTH_MODE", "none")
    monkeypatch.setenv("PENZO_API_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.delenv("PENZO_API_API_KEYS", raising=False)
    get_settings.cache_clear()
    yield
    logout_all()
    get_settings.cache_clear()
