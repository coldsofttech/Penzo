"""Rate limit sign-in attempts. The count is stored, so a restart keeps it."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable
    from typing import Any

    from sqlalchemy import ColumnElement
    from sqlalchemy.orm import Session, sessionmaker

__all__: list[str] = []


def _claim_attempt(
    sessions: sessionmaker[Session], table: type[Any], *where: ColumnElement[bool]
) -> Any:
    """Count an attempt before it is checked, so parallel guesses cannot skip the limit.

    Returns:
        The matching row, or None when there is none.

    Raises:
        TooManyAttemptsError: If the row is locked out.
    """
    from datetime import timedelta

    from sqlalchemy import select, update

    from penzo._config import _SETTINGS_FILE, _load_table
    from penzo.data._helpers import utc_now

    from .._errors import TooManyAttemptsError

    with sessions.begin() as session:
        # Writing first takes the database lock, so attempts are counted one at a time.
        session.execute(
            update(table).where(*where).values(failed_attempts=table.failed_attempts + 1)
        )
        row = session.scalar(select(table).where(*where))
        if row is None:
            return None
        now = utc_now()
        if row.locked_until is not None and row.locked_until > now:
            raise TooManyAttemptsError((row.locked_until - now).total_seconds())
        limit = _load_table(_SETTINGS_FILE, "sign_in")
        over = row.failed_attempts - limit["free_attempts"]
        if over >= 0:
            doubled = limit["first_delay_seconds"] * 2 ** min(over, 10)
            delay = min(doubled, limit["max_delay_seconds"])
            row.locked_until = now + timedelta(seconds=delay)
        return row


def _open_row(
    sessions: sessionmaker[Session],
    opener: Callable[[Any], bytearray | None],
    table: type[Any],
    *where: ColumnElement[bool],
) -> tuple[Any, bytearray] | None:
    """Try to open the row matching ``where``; a success clears the attempt count."""
    from sqlalchemy import update

    row = _claim_attempt(sessions, table, *where)
    if row is None:
        return None
    data_key = opener(row)
    if data_key is None:
        return None
    with sessions.begin() as session:
        session.execute(
            update(table).where(table.id == row.id).values(failed_attempts=0, locked_until=None)
        )
    return row, data_key


def _open_family(
    sessions: sessionmaker[Session],
    opener: Callable[[Any], bytearray | None],
    where: ColumnElement[bool],
) -> tuple[Any, bytearray] | None:
    """Try to open the active family matching ``where``."""
    from penzo._db._migrations._tables._family_tables import _FamilyRow

    return _open_row(sessions, opener, _FamilyRow, where, _FamilyRow.deleted_at.is_(None))
