"""The admin's review of what other profiles added."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from ._store import _Store

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from penzo.notifications._model import _Entry

    from ._model import PendingItem

__all__: list[str] = []


class _Reviewable(_Store):
    """``pending``, ``approve`` and ``dismiss`` for one kind. Admin only."""

    def pending(self) -> list[PendingItem]:
        """Return what waits for approval, newest first."""
        self._family.require_admin()
        with self._family._sessions()() as session:
            return self._pending(session)

    def approve(self, item_id: str) -> None:
        """Let the whole family use something a profile added."""
        with self._write() as session:
            row = self._waiting(session, item_id)
            self._check_approvable(session, row)
            self._settle(session, row, "Approved", "was approved")
            self._share(session, row)

    def dismiss(self, item_id: str) -> None:
        """Stop offering it for approval. The profile that added it keeps using it."""
        with self._write() as session:
            row = self._waiting(session, item_id)
            self._settle(session, row, "Dismissed", "was dismissed")
            row.dismissed = True

    def _title(self, session: Session, row: Any) -> str:
        """What to call a row in a list."""
        name: str = row.name
        return name

    def _check_approvable(self, session: Session, row: Any) -> None:
        """Refuse an approval that would give the family two of the same name."""

    def _share(self, session: Session, row: Any) -> None:
        """Make a row the family's, along with the category it depends on."""
        from penzo._db._vault_migrations._tables._category_tables import _CategoryRow

        row.owner_id = None
        linked = getattr(row, "parent_id", None) or getattr(row, "category_id", None)
        if linked:
            category = session.get(_CategoryRow, linked)
            if category is not None and category.owner_id is not None:
                self._share(session, category)

    def _waiting_rows(self, session: Session) -> list[Any]:
        from sqlalchemy import select

        row = self._table()
        query = select(row).where(
            row.deleted_at.is_(None), row.owner_id.is_not(None), row.dismissed.is_(False)
        )
        return list(session.scalars(query.order_by(row.created_at.desc())))

    def _waiting(self, session: Session, item_id: str) -> Any:
        """Return one row the admin may decide on."""
        from penzo.categories._errors import CategoryNotFoundError
        from penzo.data import parse_id

        self._family.require_admin()
        wanted = parse_id(item_id)
        for row in self._waiting_rows(session):
            if row.id == wanted:
                return row
        raise CategoryNotFoundError(f"{self._label} is not waiting for approval.")

    def _pending(self, session: Session) -> list[PendingItem]:
        from penzo.profiles._table import _ProfileRow

        from ._model import PendingItem

        items = []
        for row in self._waiting_rows(session):
            profile = session.get(_ProfileRow, row.owner_id)
            who = "a removed profile" if profile is None else profile.name
            items.append(PendingItem(row.id, self._title(session, row), who, row.created_at))
        return items

    def _entries(self, session: Session) -> list[_Entry]:
        """What the admin's notifications should say is waiting."""
        from penzo.notifications._model import _Entry

        return [
            _Entry(
                subject_key=item.id,
                title=f"{item.name} is waiting for approval",
                text=f"{self._label} added by {item.added_by}",
                added_at=item.added_at,
            )
            for item in self._pending(session)
        ]

    def _settle(self, session: Session, row: Any, outcome: str, verb: str) -> None:
        """Close the admin's notification, before the row stops waiting."""
        from penzo.notifications._kind_enum import NotificationKind
        from penzo.notifications._store import _resolve, _sync

        admin, kind = self._family.profile_id, NotificationKind.CATEGORY_APPROVAL
        # Made first if it was never read, so the history still has it.
        _sync(session, admin, kind, self._family._category_entries(session) or [])
        session.flush()
        _resolve(session, admin, kind, row.id, outcome, f"{self._title(session, row)} {verb}")
