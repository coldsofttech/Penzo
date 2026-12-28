"""The feed's files in the data folder."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from ._errors import FeedError

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

__all__: list[str] = []


class _Store:
    """``feed/settings.json`` and the last installed update in ``feed/installed``."""

    def __init__(self, folder: Path) -> None:
        self._folder = folder / "feed"
        self._installed = self._folder / "installed"

    def _settings(self) -> dict[str, Any]:
        import json

        try:
            data = json.loads((self._folder / "settings.json").read_bytes())
        except (OSError, ValueError):
            data = {}
        data = data if isinstance(data, dict) else {}
        sequence = data.get("sequence")
        return {
            "auto_check": data.get("auto_check") is not False,
            "sequence": sequence if isinstance(sequence, int) else 0,
        }

    def _save(self, **changes: Any) -> None:
        import json

        self._folder.mkdir(parents=True, exist_ok=True)
        partial = self._folder / "settings.json.new"
        partial.write_text(json.dumps({**self._settings(), **changes}), encoding="utf-8")
        partial.replace(self._folder / "settings.json")

    def _write(self, files: Mapping[str, bytes]) -> None:
        """Replace the installed update with ``files``, keyed by relative path."""
        from shutil import rmtree

        partial = self._folder / "installed.new"
        rmtree(partial, ignore_errors=True)
        for name, data in files.items():
            target = partial / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        rmtree(self._installed, ignore_errors=True)
        partial.replace(self._installed)

    def _read(self, name: str, max_bytes: int) -> bytes:
        """Return a file of the installed update.

        Raises:
            FeedError: If it is missing or larger than it should be.
        """
        try:
            with (self._installed / name).open("rb") as file:
                data = file.read(max_bytes + 1)
        except OSError as exc:
            raise FeedError("An installed update is incomplete.") from exc
        if len(data) > max_bytes:
            raise FeedError("An installed update is not valid.")
        return data

    def _has_update(self) -> bool:
        return self._installed.is_dir()
