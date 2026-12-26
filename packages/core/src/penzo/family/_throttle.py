"""Rate limit attempts to open a family. The count is stored, so a restart keeps it."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable

    from sqlalchemy import ColumnElement
    from sqlalchemy.orm import Session, sessionmaker

    from ._table import _FamilyRow

__all__: list[str] = []

_FREE_ATTEMPTS = 5
_FIRST_DELAY_SECONDS = 30
_MAX_DELAY_SECONDS = 15 * 60


def _claim_attempt(
    sessions: sessionmaker[Session], where: ColumnElement[bool]
) -> _FamilyRow | None:
    """Count an attempt before it is checked, so parallel guesses cannot skip the limit.

    Returns:
        The matching active family, or None when there is none.

    Raises:
        TooManyAttemptsError: If the family is locked out.
    """
    from datetime import timedelta

    from sqlalchemy import select, update

    from penzo.data import utc_now

    from ._errors import TooManyAttemptsError
    from ._table import _FamilyRow

    active = (where, _FamilyRow.deleted_at.is_(None))
    with sessions.begin() as session:
        # Writing first takes the database lock, so attempts are counted one at a time.
        session.execute(
            update(_FamilyRow).where(*active).values(failed_attempts=_FamilyRow.failed_attempts + 1)
        )
        row = session.scalar(select(_FamilyRow).where(*active))
        if row is None:
            return None
        now = utc_now()
        if row.locked_until is not None and row.locked_until > now:
            raise TooManyAttemptsError((row.locked_until - now).total_seconds())
        over = row.failed_attempts - _FREE_ATTEMPTS
        if over >= 0:
            delay = min(_FIRST_DELAY_SECONDS * 2 ** min(over, 10), _MAX_DELAY_SECONDS)
            row.locked_until = now + timedelta(seconds=delay)
        return row


def _open_family(
    sessions: sessionmaker[Session],
    opener: Callable[[_FamilyRow], bytearray | None],
    where: ColumnElement[bool],
) -> tuple[_FamilyRow, bytearray] | None:
    """Try to open the family matching ``where``; a success clears the attempt count."""
    from sqlalchemy import update

    from ._table import _FamilyRow

    row = _claim_attempt(sessions, where)
    if row is None:
        return None
    data_key = opener(row)
    if data_key is None:
        return None
    with sessions.begin() as session:
        session.execute(
            update(_FamilyRow)
            .where(_FamilyRow.id == row.id)
            .values(failed_attempts=0, locked_until=None)
        )
    return row, data_key
