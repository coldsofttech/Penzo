"""Ask where to save an export, with the window's own dialog."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastapi import Request

__all__: list[str] = []


def _choose_save_path(request: Request, file_name: str) -> str | None:
    """Return the path picked, or ``None`` if cancelled.

    Raises:
        LookupError: If there is no window, as when a browser is used.
    """
    from pathlib import Path

    window = getattr(request.app.state, "window", None)
    if window is None:
        raise LookupError("There is no window to show a dialog in.")
    kind = Path(file_name).suffix
    chosen = window.dialog(
        "save", filename=file_name, file_types=(f"{kind[1:].upper()} file (*{kind})",)
    )
    return chosen[0] if chosen else None
