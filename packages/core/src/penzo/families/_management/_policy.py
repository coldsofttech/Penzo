from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

__all__: list[str] = []


def _active_count(session: Session) -> int:
    """Return the number of active families (deleted_at IS NULL)."""
    from sqlalchemy import func, select

    from penzo._db._migrations._tables._family_tables import _FamilyRow

    stmt = select(func.count(_FamilyRow.id)).where(_FamilyRow.deleted_at.is_(None))
    return session.execute(stmt).scalar_one()


def _enforce_limit(session: Session, limit: int | None) -> int:
    """Enforce the family limit by checking active families against ``limit``.

    Raises:
        FamilyLimitError: If the number of active families exceeds the limit.
    """
    from .._errors import FamilyLimitError

    count = _active_count(session)

    if limit is not None and count > limit:
        raise FamilyLimitError("Free allows one family on a computer; Pro allows more.")
    return count


def _writable_ids(session: Session, limit: int | None) -> list[str]:
    """Return IDs of active families that remain writable based on the limit.

    If no limit is set, all active family IDs are returned.
    Otherwise, only the first `limit` IDs are returned, ordered by
    is_primary descending and created_at ascending.
    """
    from sqlalchemy import select

    from penzo._db._migrations._tables._family_tables import _FamilyRow

    stmt = (
        select(_FamilyRow.id)
        .where(_FamilyRow.deleted_at.is_(None))
        .order_by(_FamilyRow.is_primary.desc(), _FamilyRow.created_at.asc())
    )

    if limit is not None:
        stmt = stmt.limit(limit)

    return [row[0] for row in session.execute(stmt).all()]
