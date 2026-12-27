"""The default category rows of a new or upgraded family."""

from __future__ import annotations

from typing import Any

__all__: list[str] = []


def _default_rows() -> list[dict[str, Any]]:
    """Return the shipped categories as rows. Ids follow the keys, so every family's match."""
    from uuid import NAMESPACE_URL, uuid5

    from penzo._config import _CATEGORIES_FILE, _load_array
    from penzo.data import utc_now

    now = utc_now()
    rows: list[dict[str, Any]] = []

    def add(key: str, name: str, kind: str, parent: str | None, system: bool) -> str:
        row_id = str(uuid5(NAMESPACE_URL, f"penzo:category:{key}"))
        rows.append(
            {
                "id": row_id,
                "created_at": now,
                "key": key,
                "name": name,
                "type": kind,
                "parent_id": parent,
                "system": system,
                "dismissed": False,
                "position": len(rows),
            }
        )
        return row_id

    for category in _load_array(_CATEGORIES_FILE, "category"):
        key, kind, system = category["key"], category["type"], category.get("system", False)
        parent = add(key, category["name"], kind, None, system)
        for sub in category["subcategories"]:
            fixed = sub["key"] == "uncategorised"
            add(f"{key}.{sub['key']}", sub["name"], kind, parent, fixed)
    return rows
