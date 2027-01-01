from __future__ import annotations

from typing import TYPE_CHECKING

from ._store import _sync

if TYPE_CHECKING:
    import builtins
    from collections.abc import Callable, Mapping

    from sqlalchemy.orm import Session

    from penzo._db._vault_migrations._tables._notification_tables import _NotificationRow
    from penzo.families import FamilySession

    from ._kind_enum import NotificationKind
    from ._model import Notification, _Entry

    # What is true now for the signed-in profile, or None if this kind is not for them.
    _Source = Callable[[Session], list[_Entry] | None]

__all__ = ["Notifications"]


class Notifications:
    """The signed-in profile's notifications. Reached through ``FamilySession.notifications``."""

    def __init__(self, family: FamilySession, sources: Mapping[NotificationKind, _Source]) -> None:
        self._family = family
        self._sources = sources

    def list(self) -> list[Notification]:
        """Bring them up to date and return them: open ones first, then newest first."""
        with self._family._sessions().begin() as session:
            for kind, source in self._sources.items():
                entries = source(session)
                if entries is not None:
                    _sync(session, self._family.profile_id, kind, entries)
            session.flush()
            found = [self._to_info(row) for row in self._rows(session)]
        found.sort(key=lambda each: each.created_at, reverse=True)
        return sorted(found, key=lambda each: each.resolved)

    def add_export(self, file_name: str, error: str = "") -> None:
        """Tell the profile that an export to ``file_name`` finished, or why it did not."""
        from penzo._db._vault_migrations._tables._notification_tables import _NotificationRow
        from penzo.data._helpers import new_id, utc_now

        from ._kind_enum import NotificationKind

        title = "Export failed" if error else "Export complete"
        text = f"{file_name}: {error}" if error else f"{file_name} was saved."
        key = new_id()
        with self._family._sessions().begin() as session:
            session.add(
                _NotificationRow(
                    id=key,
                    created_at=utc_now(),
                    recipient_id=self._family.profile_id,
                    kind=NotificationKind.EXPORT.value,
                    subject_key=key,
                    title=title,
                    text=text[:500],
                    # Nothing to decide: it is over, though still unread.
                    outcome="Failed" if error else "Completed",
                )
            )

    def mark_read(self, notification_id: str) -> None:
        """Mark one as read.

        Raises:
            NotificationNotFoundError: If the profile has no such notification.
        """
        from penzo._db._vault_migrations._tables._notification_tables import _NotificationRow
        from penzo.data._helpers import parse_id, utc_now

        from ._errors import NotificationNotFoundError

        with self._family._sessions().begin() as session:
            row = session.get(_NotificationRow, parse_id(notification_id))
            if row is None or row.recipient_id != self._family.profile_id:
                raise NotificationNotFoundError("Notification not found.")
            row.read_at = row.read_at or utc_now()

    def mark_all_read(self) -> None:
        """Mark every one of the profile's notifications as read."""
        from penzo.data._helpers import utc_now

        with self._family._sessions().begin() as session:
            for row in self._rows(session):
                row.read_at = row.read_at or utc_now()

    def _rows(self, session: Session) -> builtins.list[_NotificationRow]:
        from sqlalchemy import select

        from penzo._db._vault_migrations._tables._notification_tables import _NotificationRow

        query = select(_NotificationRow).where(
            _NotificationRow.recipient_id == self._family.profile_id
        )
        return [*session.scalars(query)]

    @staticmethod
    def _to_info(row: _NotificationRow) -> Notification:
        from ._kind_enum import NotificationKind
        from ._model import Notification

        return Notification(
            id=row.id,
            kind=NotificationKind(row.kind),
            title=row.title,
            text=row.text,
            created_at=row.created_at,
            read=row.read_at is not None,
            resolved=row.resolved_at is not None,
            outcome=row.outcome,
        )
