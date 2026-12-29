"""Turn a saved merchant into what callers get back."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .._model import MerchantInfo

__all__: list[str] = []


def _merchant_info(row: Any, words: dict[str, tuple[str, ...]]) -> MerchantInfo:
    """Describe a merchant, with the words shipped for it and those the family added."""
    from penzo.merchants._model import MerchantInfo

    from .._region_enum import MerchantRegion
    from ._types import _stored_type

    return MerchantInfo(
        row.id,
        row.name,
        row.category_id,
        row.owner_id is None,
        _stored_type(row.type),
        row.system,
        MerchantRegion(row.region) if row.region else None,
        words.get(row.id, ()) if row.system else (),
        tuple(row.keywords or ()),
    )
