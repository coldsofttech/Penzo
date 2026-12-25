from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

import penzo

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path


@pytest.fixture
def c(tmp_path: Path) -> Iterator[penzo.Client]:
    with penzo.client(tmp_path / "sub" / "p.db") as client:
        yield client
