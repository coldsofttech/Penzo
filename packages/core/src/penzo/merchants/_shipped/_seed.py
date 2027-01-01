"""The merchants Penzo and its add-ons ship, saved as rows of a family."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import Any

    from penzo.families import FamilySession

__all__: list[str] = []


def _merchant_id(name: str) -> str:
    """Return the id of a shipped merchant. Every family's matches."""
    from uuid import NAMESPACE_URL, uuid5

    return str(uuid5(NAMESPACE_URL, f"penzo:merchant:{name}"))


def _shipped(family: FamilySession) -> list[dict[str, Any]]:
    """Return the merchants Penzo and its add-ons ship, once each."""
    from penzo._config import _MERCHANTS_FILE, _load_array

    added = [
        each
        for each in family._families._addon_entries("merchants")
        if isinstance(each.get("name"), str) and isinstance(each.get("category"), str)
    ]
    # An older add-on may repeat one of Penzo's own, which wins.
    own = _load_array(_MERCHANTS_FILE, "merchant")
    return list({_merchant_id(each["name"]): each for each in [*added, *own]}.values())


def _sync_merchants(family: FamilySession) -> None:
    """Add the shipped merchants the family lacks, and those the add-ons add.

    One whose name the family already shares is not added. An add-on's merchant waits for its
    category.
    """
    if family.read_only:
        return
    from sqlalchemy import select

    from penzo._config import _MERCHANTS_FILE, _load_array
    from penzo._db._vault_migrations._tables._category_tables import _CategoryRow, _MerchantRow
    from penzo.categories._rows._seed import _key_id
    from penzo.data._helpers import utc_now

    from .._fields._regions import _known_region

    own = _load_array(_MERCHANTS_FILE, "merchant")
    shipped = _shipped(family)
    with family._sessions()() as session:
        rows = list(session.scalars(select(_MerchantRow)))
    known = {row.id for row in rows}
    names = {r.name.casefold() for r in rows if r.deleted_at is None and r.owner_id is None}
    wanted = [
        each
        for each in shipped
        if _merchant_id(each["name"]) not in known and each["name"].casefold() not in names
    ]
    regions = {_merchant_id(each["name"]): _known_region(each.get("region")) for each in shipped}
    # Merchants saved before they had a region.
    blank = [row.id for row in rows if row.system and not row.region and regions.get(row.id)]
    if not wanted and not blank:
        return
    with family._sessions().begin() as session:
        live = select(_CategoryRow.id).where(_CategoryRow.deleted_at.is_(None))
        categories = set(session.scalars(live))
        now = utc_now()
        for row in session.scalars(select(_MerchantRow).where(_MerchantRow.id.in_(blank))):
            row.region = regions[row.id]
        own_names = {each["name"] for each in own}
        for each in wanted:
            category = _key_id(each["category"])
            if category not in categories and each["name"] not in own_names:
                continue
            session.add(
                _MerchantRow(
                    id=_merchant_id(each["name"]),
                    name=each["name"],
                    category_id=category if category in categories else None,
                    type=each.get("type"),
                    system=True,
                    region=regions[_merchant_id(each["name"])],
                    created_at=now,
                )
            )
