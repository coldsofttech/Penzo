"""Access to the rows of one kind, and who may see and change them."""

from __future__ import annotations

from contextlib import contextmanager
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Generator

    from sqlalchemy.orm import Session

    from penzo.family._session import FamilySession

__all__: list[str] = []


class _Store:
    """Base of each list. A subclass names its row class and what to call it."""

    _label: str

    def __init__(self, family: FamilySession) -> None:
        self._family = family

    @staticmethod
    def _table() -> Any:
        raise NotImplementedError

    @contextmanager
    def _write(self) -> Generator[Session]:
        from penzo.family._errors import ReadOnlyFamilyError

        if self._family.read_only:
            raise ReadOnlyFamilyError("This family is read-only on the current plan.")
        with self._family._sessions().begin() as session:
            yield session

    def _rows(self, session: Session, table: Any = None) -> list[Any]:
        """Return the rows the signed-in profile can use: the family's and its own."""
        from sqlalchemy import or_, select

        row = table or self._table()
        mine = or_(row.owner_id.is_(None), row.owner_id == self._family.profile_id)
        return list(session.scalars(select(row).where(row.deleted_at.is_(None), mine)))

    def _row(self, session: Session, row_id: str, table: Any = None) -> Any:
        """Return one row the signed-in profile can use."""
        from penzo.categories._errors import CategoryNotFoundError
        from penzo.data import parse_id

        row = session.get(table or self._table(), parse_id(row_id))
        if (
            row is None
            or row.deleted_at is not None
            or row.owner_id not in (None, self._family.profile_id)
        ):
            label = "Category" if table else self._label
            raise CategoryNotFoundError(f"{label} not found.")
        return row

    def _changeable(self, session: Session, row_id: str) -> Any:
        """Return a row to change: the admin any it can see, others only what they added."""
        row = self._row(session, row_id)
        if row.owner_id != self._family.profile_id:
            self._family.require_admin()
        return row

    def _new(self, **values: Any) -> Any:
        """Build a row. The admin's is for the family; anyone else's waits for the admin."""
        from penzo.data import new_id, utc_now

        owner = None if self._family.is_admin else self._family.profile_id
        return self._table()(id=new_id(), created_at=utc_now(), owner_id=owner, **values)
