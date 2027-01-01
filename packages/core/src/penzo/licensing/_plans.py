"""What Free and Pro give, counted from the data files and the installed add-ons."""

from __future__ import annotations

from typing import Any

__all__: list[str] = []


def _plan_comparison(host: object) -> dict[str, Any]:
    """Return the Free limits, and how much built-in content each plan has.

    A Pro count is ``None`` when the add-on that brings the content is not installed, or
    only lists it once licensed.
    """
    from penzo.addons._discover import _load_addons

    return _compare(_load_addons(host))


def _compare(addons: list[Any]) -> dict[str, Any]:
    """Return the comparison for these add-ons; with none, what Free alone knows."""
    from penzo._config import (
        _BUILTIN_RULES_FILE,
        _CATEGORIES_FILE,
        _ICONS_FILE,
        _INSTITUTIONS_FILE,
        _MERCHANTS_FILE,
        _load_table,
    )
    from penzo.addons._limits import _addon_entries, _free_limits
    from penzo.profiles import Avatar

    def _content(free: list[Any], method: str) -> dict[str, int | None]:
        keys = {_key(entry) for entry in free}
        added = {_key(entry) for entry in _addon_entries(method, addons)} - keys
        return {"free": len(keys), "pro": len(keys | added) if added else None}

    categories = list(_load_table(_CATEGORIES_FILE, "category"))
    all_categories = [*categories, *_addon_entries("categories", addons)]
    pro_categories = len(all_categories) > len(categories)

    def _subcategories(entries: list[Any]) -> int:
        return len(
            {(entry["key"], sub["key"]) for entry in entries for sub in entry["subcategories"]}
        )

    return {
        "limits": _free_limits(),
        "content": {
            "institutions": _content(
                list(_load_table(_INSTITUTIONS_FILE, "institutions")), "institutions"
            ),
            "categories": _content(categories, "categories"),
            "subcategories": {
                "free": _subcategories(categories),
                "pro": _subcategories(all_categories) if pro_categories else None,
            },
            "icons": _content(list(_load_table(_ICONS_FILE, "icons")), "icons"),
            "avatars": _content([{"key": each.value} for each in Avatar], "avatars"),
            "merchant_types": _content(
                list(_load_table(_MERCHANTS_FILE, "merchant_type")), "merchant_types"
            ),
            "merchants": _content(list(_load_table(_MERCHANTS_FILE, "merchant")), "merchants"),
            "rules": _rules(list(_load_table(_BUILTIN_RULES_FILE, "rule")), addons),
        },
    }


def _key(entry: Any) -> str:
    """Return what names an entry, so one in both plans is counted once."""
    if isinstance(entry, str):
        return entry
    return str(entry.get("key") or entry.get("name"))


def _rules(free: list[Any], addons: list[Any]) -> dict[str, int | None]:
    """Count the rules. They have no names, so the add-on's are all extra."""
    from penzo.addons._limits import _addon_entries

    added = len(_addon_entries("category_rules", addons))
    return {"free": len(free), "pro": len(free) + added if added else None}
