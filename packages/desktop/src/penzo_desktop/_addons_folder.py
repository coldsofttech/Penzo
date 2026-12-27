"""The ``addons`` folder beside the installed app, which the Pro setup fills."""

from __future__ import annotations


def _add_addons_folder() -> None:
    """Make the add-ons installed beside the frozen app importable. No-op from source."""
    import sys
    from pathlib import Path

    if not getattr(sys, "frozen", False):
        return
    folder = Path(sys.executable).resolve().parent / "addons"
    text = str(folder)
    # Appended, so an add-on folder can never replace a module of the app.
    if folder.is_dir() and text not in sys.path:
        sys.path.append(text)
