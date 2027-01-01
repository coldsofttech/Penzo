"""What the plan adds to and allows of categories."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from penzo.families import FamilySession

__all__: list[str] = []

# After Penzo's own categories, and before the family's.
_FIRST_POSITION = 1000


def _planned(family: FamilySession) -> list[tuple[dict[str, Any], bool]]:
    """Return each add-on category as a row, parents first, and whether it can be chosen."""
    from penzo.icons import is_icon

    from .._rows._seed import _key_id, _row_values
    from .._type_enum import CategoryType
    from ._icons import _added_icons

    added = _added_icons(family)

    def icon(entry: dict[str, Any]) -> str:
        name = str(entry.get("icon"))
        return name if is_icon(name) or name in added else "tag"

    planned: list[tuple[dict[str, Any], bool]] = []
    for entry in family._families._addon_entries("categories"):
        try:
            key, kind = str(entry["key"]), CategoryType(entry["type"]).value
            available = entry.get("available") is True
            parent = _row_values(key, str(entry["name"]), kind, None, False, 0, icon(entry))
            subs = [
                _row_values(
                    f"{key}.{sub['key']}", str(sub["name"]), kind, _key_id(key), False, 0, icon(sub)
                )
                for sub in entry["subcategories"]
            ]
        except (KeyError, TypeError, ValueError):
            continue
        for row in (parent, *subs):
            row["position"] = _FIRST_POSITION + len(planned)
            planned.append((row, available))
    return planned


def _sync_plan(family: FamilySession) -> frozenset[str]:
    """Add the licensed categories the family lacks, and return the ids it may not choose.

    A removed one is not added again, nor one whose name the family already uses beside it.
    """
    from sqlalchemy import select
    from sqlalchemy.dialects.sqlite import insert

    from penzo._config import _CATEGORIES_FILE, _load_array
    from penzo._db._vault_migrations._tables._category_tables import _CategoryRow
    from penzo.data._helpers import utc_now

    from .._rows._seed import _key_id

    planned = _planned(family)
    if not planned:
        return frozenset()
    # An entry with one of Penzo's own keys only adds subcategories: that category stays free.
    own = {_key_id(each["key"]) for each in _load_array(_CATEGORIES_FILE, "category")}
    locked = frozenset(row["id"] for row, available in planned if not available) - own
    wanted = [row for row, available in planned if available and row["id"] not in own]
    if wanted and not family.read_only:
        with family._sessions().begin() as session:
            rows = list(session.scalars(select(_CategoryRow)))
            known = {row.id for row in rows}
            live = {row.id for row in rows if row.deleted_at is None}
            names = {(r.parent_id, r.name.casefold()) for r in rows if r.deleted_at is None}
            now = utc_now()
            for values in wanted:
                beside = (values["parent_id"], values["name"].casefold())
                if values["id"] in known or beside in names:
                    continue
                if values["parent_id"] is None or values["parent_id"] in live:
                    # Requests that run at once each find it missing: only one may add it.
                    row = insert(_CategoryRow).values(**values, created_at=now)
                    session.execute(row.on_conflict_do_nothing())
                    live.add(values["id"])
    return locked


def _hidden(session: Session, rows: list[Any], locked: frozenset[str]) -> set[str]:
    """Return the locked categories that nothing uses, so they are not offered."""
    from sqlalchemy import select

    from penzo._db._vault_migrations._tables._category_tables import _MerchantRow, _RuleRow
    from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow

    used: set[str | None] = set()
    for table in (_RuleRow, _MerchantRow):
        query = select(table.category_id).where(table.deleted_at.is_(None))
        if table is _MerchantRow:
            query = query.where(table.system.is_(False))
        used.update(session.scalars(query))
    used.update(session.scalars(select(_TxnLineRow.category_id).distinct()))
    used.update(row.parent_id for row in rows if row.id not in locked or row.id in used)
    return {row_id for row_id in locked if row_id not in used}


def _check_unlocked(row: Any, locked: frozenset[str]) -> None:
    """Refuse a new use of a category the plan leaves out."""
    if row.id in locked:
        from .._errors import CategoryLimitError

        raise CategoryLimitError(f"{row.name} needs Pro.")


def _check_room(count: int, limit: int | None, what: str) -> None:
    """Refuse a change that leaves more than the plan allows."""
    if limit is not None and count > limit:
        from .._errors import CategoryLimitError

        raise CategoryLimitError(f"Free allows {limit} {what}; Pro allows more.")


def _switched_off(family: FamilySession) -> set[str]:
    """Return the categories of features the admin has not turned on."""
    from .._rows._seed import _key_id

    return set() if family.family_transfers else {_key_id("transfers.between_family_accounts")}
