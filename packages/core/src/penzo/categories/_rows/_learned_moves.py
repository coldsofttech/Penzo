"""Learned choices follow a category that is removed or merged."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from penzo.families import FamilySession

__all__: list[str] = []


def _move_learned(family: FamilySession, session: Session, ids: set[str], into: str | None) -> None:
    """Let the add-on say what becomes of them, licensed or not, so none is left behind."""
    from sqlalchemy import select

    from penzo._db._vault_migrations._tables._category_tables import _LearnedRow
    from penzo.addons._asked import _asked

    query = select(_LearnedRow).where(_LearnedRow.category_id.in_(ids))
    rows = list(session.scalars(query))
    if not rows:
        return
    entries = [{"id": row.id, "category_id": row.category_id} for row in rows]
    moved = _asked(family, "moved_learned", entries, into)
    if moved is None:
        return
    kept = {entry["id"]: entry["category_id"] for entry in moved}
    for row in rows:
        if row.id in kept:
            row.category_id = kept[row.id]
        else:
            session.delete(row)
