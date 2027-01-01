"""Keeping the stored notifications in step with what is true."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from penzo._db._vault_migrations._tables._notification_tables import _NotificationRow

    from ._kind_enum import NotificationKind
    from ._model import _Entry

__all__: list[str] = []


def _open_rows(
    session: Session, recipient: str, kind: NotificationKind
) -> dict[str, _NotificationRow]:
    from sqlalchemy import select

    from penzo._db._vault_migrations._tables._notification_tables import _NotificationRow

    query = select(_NotificationRow).where(
        _NotificationRow.recipient_id == recipient,
        _NotificationRow.kind == kind.value,
        _NotificationRow.resolved_at.is_(None),
    )
    return {row.subject_key: row for row in session.scalars(query)}


def _close(row: _NotificationRow, outcome: str) -> None:
    from penzo.data._helpers import utc_now

    row.resolved_at = utc_now()
    # Dealt with, so there is nothing new in it to read.
    row.read_at = row.read_at or row.resolved_at
    row.outcome = outcome[:200]


def _sync(session: Session, recipient: str, kind: NotificationKind, entries: list[_Entry]) -> None:
    """Add what is new, refresh what changed and close what is no longer true."""
    from penzo._db._vault_migrations._tables._notification_tables import _NotificationRow
    from penzo.data._helpers import new_id

    open_rows = _open_rows(session, recipient, kind)
    for entry in entries:
        row = open_rows.pop(entry.subject_key, None)
        if row is None:
            row = _NotificationRow(
                id=new_id(),
                created_at=entry.added_at,
                recipient_id=recipient,
                kind=kind.value,
                subject_key=entry.subject_key,
            )
            session.add(row)
        row.title, row.text = entry.title[:200], entry.text[:500]
    for row in open_rows.values():
        row.title = row.title.replace(" is waiting for approval", " is no longer waiting")
        _close(row, "No longer waiting")


def _resolve(
    session: Session,
    recipient: str,
    kind: NotificationKind,
    subject_key: str,
    outcome: str,
    title: str,
) -> None:
    """Close the open notification about one subject, saying what was decided."""
    row = _open_rows(session, recipient, kind).get(subject_key)
    if row is not None:
        row.title = title[:200]
        _close(row, outcome)
