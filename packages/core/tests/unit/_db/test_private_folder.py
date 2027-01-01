from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from penzo._db._files import _create_private_folder

if TYPE_CHECKING:
    from pathlib import Path


@pytest.mark.parametrize(("platform", "mode"), [("win32", 0o777), ("linux", 0o700)])
def test_folder_mode_depends_on_the_platform(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, platform: str, mode: int
) -> None:
    made: list[int] = []
    monkeypatch.setattr("sys.platform", platform)
    monkeypatch.setattr("os.makedirs", lambda _folder, mode, exist_ok: made.append(mode))

    _create_private_folder(tmp_path / "data")

    assert made == [mode]
