"""The npm packages that are bundled into the front end."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


def _npm_runtime(ui: Path) -> dict[str, str]:
    """Return the name and declared licence of each runtime package in the lockfile."""
    import json

    lock = json.loads((ui / "package-lock.json").read_text(encoding="utf-8"))
    return {
        path.rpartition("node_modules/")[2]: entry.get("license", "Unknown")
        for path, entry in lock["packages"].items()
        if path and not entry.get("dev")
    }


def _npm_licence_texts(ui: Path) -> list[str]:
    """Return a section for each runtime package, with its licence files.

    Raises:
        SystemExit: If a package is not installed, so its licence would be missing.
    """
    rule = "=" * 78
    parts = []
    for name, licence in sorted(_npm_runtime(ui).items()):
        folder = ui / "node_modules" / name
        if not folder.is_dir():
            raise SystemExit(f"{name} is not installed; run npm ci in {ui}.")
        parts.append(f"\n{rule}\n{name} ({licence})\n{rule}\n")
        for path in sorted(folder.iterdir()):
            if path.is_file() and path.name.upper().startswith(("LICEN", "COPYING", "NOTICE")):
                text = path.read_text(encoding="utf-8", errors="replace")
                parts.append(f"\n--- {path.name} ---\n{text}")
    return parts
