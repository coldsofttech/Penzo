"""The days the family's months and weeks start on."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sqlalchemy.orm import Session, sessionmaker

__all__: list[str] = []

_MONTH_START = "month_start_day"
_WEEK_START = "week_start_day"
# Every month has these days, so a month never starts on a missing one.
_LAST_START = 28
_SUNDAY = 6


class _SessionCalendar:
    """Mixin for the calendar settings of ``FamilySession``."""

    if TYPE_CHECKING:

        def _sessions(self) -> sessionmaker[Session]: ...

        def _save_family_setting(self, key: str, value: str) -> None: ...

    @property
    def month_start_day(self) -> int:
        """The day of the month the family's months start on. The 1st until the admin chooses."""
        return self._day_setting(_MONTH_START, 1)

    def set_month_start_day(self, day: int) -> None:
        """Choose the day the family's months start on, from 1 to 28. Admin only.

        Raises:
            ValueError: If the day is outside that range.
        """
        if type(day) is not int or not 1 <= day <= _LAST_START:
            raise ValueError("The month can start on a day from 1 to 28.")
        self._save_family_setting(_MONTH_START, str(day))

    @property
    def week_start_day(self) -> int:
        """The day weeks start on, from 0 for Monday to 6 for Sunday. Monday until chosen."""
        return self._day_setting(_WEEK_START, 0)

    def set_week_start_day(self, day: int) -> None:
        """Choose the day weeks start on, from 0 for Monday to 6 for Sunday. Admin only.

        Raises:
            ValueError: If the day is outside that range.
        """
        if type(day) is not int or not 0 <= day <= _SUNDAY:
            raise ValueError("The week can start on a day from 0 (Monday) to 6 (Sunday).")
        self._save_family_setting(_WEEK_START, str(day))

    def _day_setting(self, key: str, fallback: int) -> int:
        from penzo._db._vault_migrations._tables._vault_tables import _MetaRow

        with self._sessions()() as session:
            row = session.get(_MetaRow, key)
        return fallback if row is None else int(row.value)
