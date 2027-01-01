"""The admin's review of what profiles added."""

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

    # The notification the admin gets, and the family's list of what it should say.
    _notice = "category_approval"
    _notice_entries = "_category_entries"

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
            row.owner_id = None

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
        """Refuse while the category it depends on is not the family's yet."""
        linked = getattr(row, "parent_id", None) or getattr(row, "category_id", None)
        if not linked:
            return
        from penzo._db._vault_migrations._tables._category_tables import _CategoryRow

        category = session.get(_CategoryRow, linked)
        if category is None or category.owner_id is None:
            return
        from penzo.categories import CategoryError

        kind = "subcategory" if category.parent_id else "category"
        if category.dismissed:
            named = f'The {kind} "{category.name}"'
            raise CategoryError(f"{named} was dismissed, so this cannot be shared.")
        raise CategoryError(f'Approve the {kind} "{category.name}" first.')

    def _waiting_rows(self, session: Session) -> list[Any]:
        from sqlalchemy import select

        row = self._table()
        query = select(row).where(
            row.deleted_at.is_(None), row.owner_id.is_not(None), row.dismissed.is_(False)
        )
        return list(session.scalars(query.order_by(row.created_at.desc())))

    def _waiting(self, session: Session, item_id: str) -> Any:
        """Return one row the admin may decide on."""
        from penzo.categories import CategoryNotFoundError
        from penzo.data._helpers import parse_id

        self._family.require_admin()
        wanted = parse_id(item_id)
        for row in self._waiting_rows(session):
            if row.id == wanted:
                return row
        raise CategoryNotFoundError(f"{self._label} is not waiting for approval.")

    def _pending(self, session: Session) -> list[PendingItem]:
        from penzo._db._vault_migrations._tables._profile_tables import _ProfileRow

        from ._model import PendingItem

        items = []
        for row in self._waiting_rows(session):
            profile = session.get(_ProfileRow, row.owner_id)
            who = "a removed profile" if profile is None else profile.name
            title = self._title(session, row)
            child = getattr(row, "parent_id", None) is not None
            items.append(PendingItem(row.id, title, who, row.created_at, child))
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

        admin, kind = self._family.profile_id, NotificationKind(self._notice)
        # Made first if it was never read, so the history still has it.
        _sync(session, admin, kind, getattr(self._family, self._notice_entries)(session) or [])
        session.flush()
        _resolve(session, admin, kind, row.id, outcome, f"{self._title(session, row)} {verb}")
