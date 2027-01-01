"""The log files: what each mode writes, the saved settings, and what is deleted."""

from __future__ import annotations

import logging
from datetime import date, timedelta
from typing import TYPE_CHECKING

import pytest

import penzo
from penzo.logs import LogMode, LogSettings
from penzo.logs._setup import _stop

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path


@pytest.fixture
def client(tmp_path: Path) -> Iterator[penzo.Client]:
    with penzo.client(tmp_path) as opened:
        yield opened
    _stop()


def _written(folder: Path) -> str:
    return "".join(path.read_text("utf-8") for path in (folder / "logs").glob("*.log"))


@pytest.mark.parametrize(
    ("mode", "found"),
    [
        (LogMode.OFF, set()),
        (LogMode.ERRORS, {"an-error"}),
        (LogMode.NORMAL, {"an-error", "some-info"}),
        (LogMode.DEBUG, {"an-error", "some-info", "a-detail"}),
    ],
)
def test_each_mode_writes_its_levels(
    client: penzo.Client, tmp_path: Path, mode: LogMode, found: set[str]
) -> None:
    client.set_log_settings(LogSettings(mode))
    logger = logging.getLogger("penzo.test")
    logger.error("an-error")
    logger.info("some-info")
    logger.debug("a-detail")

    written = _written(tmp_path)

    assert {each for each in ("an-error", "some-info", "a-detail") if each in written} == found
    assert client.log_settings().mode is mode


def test_old_files_are_deleted(client: penzo.Client, tmp_path: Path) -> None:
    client.set_log_settings(LogSettings(keep_days=2))
    old = tmp_path / "logs" / f"penzo-{date.today() - timedelta(days=2)}.log"
    old.parent.mkdir(exist_ok=True)
    old.write_text("old", "utf-8")
    client.set_log_settings(LogSettings(keep_days=2))

    logging.getLogger("penzo.test").info("new")

    assert not old.exists()


@pytest.mark.parametrize("values", [{"mode": "loud"}, {"keep_days": 0}, {"max_mb": 1001}])
def test_a_setting_out_of_range_is_refused(values: dict[str, object]) -> None:
    with pytest.raises(ValueError, match=r"loud|whole number"):
        LogSettings(**values)  # type: ignore[arg-type]
