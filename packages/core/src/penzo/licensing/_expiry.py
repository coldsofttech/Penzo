"""Days left on a licence, and whether its expiry notice is due."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    from ._models import LicenseInfo

__all__: list[str] = []

# Only these say the licence is, or was, good on this computer.
_DATED_STATUSES = frozenset({"ok", "expired"})


def _with_expiry(info: LicenseInfo, path: Path) -> LicenseInfo:
    """Add the days left, and the notice to show unless it has been closed."""
    from dataclasses import replace

    if info.type is None or info.expires is None or info.status not in _DATED_STATUSES:
        return info
    left = _days_left(info.expires)
    due = _threshold(left)
    if due is not None and _closed(path, info.expires, due):
        due = None
    return replace(info, days_left=left, notice=due)


def _dismiss(info: LicenseInfo, path: Path) -> None:
    """Close the notice that is showing, until the next threshold is reached."""
    import json

    if info.notice is None or info.expires is None:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_name(f"{path.name}.new")
    closed = {"expires": info.expires.isoformat(), "threshold": info.notice}
    partial.write_text(json.dumps(closed), encoding="utf-8")
    partial.replace(path)


def _days_left(expires: datetime) -> int:
    """Count calendar days, local time, until ``expires``; never below zero."""
    from datetime import date

    last = expires.astimezone().date() if expires.tzinfo else expires.date()
    return max(0, (last - date.today()).days)


def _threshold(days_left: int) -> int | None:
    """Return the nearest notice threshold reached, or ``None`` if none has been."""
    from penzo._config import _LICENSING_FILE, _load_table

    days = _load_table(_LICENSING_FILE, "notice")["days"]
    return min((each for each in days if days_left <= each), default=None)


def _closed(path: Path, expires: datetime, due: int) -> bool:
    import json

    try:
        data = json.loads(path.read_bytes())
        return bool(data["expires"] == expires.isoformat() and data["threshold"] <= due)
    except (OSError, ValueError, KeyError, TypeError):
        return False
