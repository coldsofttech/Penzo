"""The default category rows of a new or upgraded family."""

from __future__ import annotations

from typing import Any

__all__: list[str] = []


def _key_id(key: str) -> str:
    """Return the id of a shipped category. Every family's matches."""
    from uuid import NAMESPACE_URL, uuid5

    return str(uuid5(NAMESPACE_URL, f"penzo:category:{key}"))


def _row_values(
    key: str, name: str, kind: str, parent: str | None, system: bool, position: int, icon: str
) -> dict[str, Any]:
    """Return a shipped category as a row, without the time it was added."""
    return {
        "id": _key_id(key),
        "key": key,
        "name": name,
        "type": kind,
        "parent_id": parent,
        "system": system,
        "icon": icon,
        "dismissed": False,
        "position": position,
    }


def _default_rows() -> list[dict[str, Any]]:
    """Return the shipped categories as rows. Ids follow the keys, so every family's match."""
    from penzo._config import _CATEGORIES_FILE, _load_array
    from penzo.data._helpers import utc_now

    now = utc_now()
    rows: list[dict[str, Any]] = []

    def add(key: str, data: dict[str, Any], kind: str, parent: str | None) -> str:
        name, system, icon = data["name"], data.get("system", False), data["icon"]
        values = _row_values(key, name, kind, parent, system, len(rows), icon)
        rows.append(values | {"created_at": now})
        return str(values["id"])

    for category in _load_array(_CATEGORIES_FILE, "category"):
        key, kind = category["key"], category["type"]
        parent = add(key, category, kind, None)
        for sub in category["subcategories"]:
            add(f"{key}.{sub['key']}", sub, kind, parent)
    return rows
