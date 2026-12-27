"""The merchant types: Penzo's own and those the add-ons add."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ._type_enum import MerchantType

__all__: list[str] = []

# Shown for no type, an unknown one, or one without a usable icon name.
_NO_ICON = "tag"


@dataclass(frozen=True)
class MerchantTypeInfo:
    """A type a merchant can have. ``available`` is False when it needs a license."""

    key: str
    name: str
    available: bool = True
    icon: str = _NO_ICON


def _icon_name(value: Any) -> str:
    """Return ``value`` if it can name a Bootstrap icon, else the generic icon."""
    import re

    named = isinstance(value, str) and re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", value)
    return value if named else _NO_ICON


def _added_types(family: Any) -> dict[str, MerchantTypeInfo]:
    """Return the types the add-ons add, by key."""
    added: dict[str, MerchantTypeInfo] = {}
    for entry in family._families._addon_entries("merchant_types"):
        key, name = entry.get("key"), entry.get("name")
        if isinstance(key, str) and isinstance(name, str):
            available = entry.get("available") is True
            added[key] = MerchantTypeInfo(key, name, available, _icon_name(entry.get("icon")))
    return added


def _all_types(family: Any) -> list[MerchantTypeInfo]:
    """Return Penzo's types, then those the add-ons add."""
    from penzo._config import _load_rows

    own = {
        key: MerchantTypeInfo(key, entry["name"], icon=_icon_name(entry.get("icon")))
        for key, entry in _load_rows("merchants.penzo.toml", "merchant_type").items()
    }
    added = [each for key, each in _added_types(family).items() if key not in own]
    return [*own.values(), *added]


def _type_code(value: MerchantType | str | None, family: Any) -> str | None:
    """Return the code to store for a merchant type, ``None`` for no type."""
    if value is None:
        return None
    from penzo.categories._errors import CategoryError

    usable = {each.key: each.available for each in _all_types(family)}
    if usable.get(value):
        return str(value)
    if value in usable:
        raise CategoryError(f"The merchant type {str(value)!r} needs a license.")
    allowed = ", ".join(key for key, available in usable.items() if available)
    raise CategoryError(f"Merchant type must be one of: {allowed}.")


def _stored_type(code: str | None) -> MerchantType | str | None:
    """Return Penzo's enum member for a stored code, or the code itself for an add-on's type."""
    from ._type_enum import MerchantType

    if not code:
        return None
    return MerchantType(code) if code in set(MerchantType) else code
