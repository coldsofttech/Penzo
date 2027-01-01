"""What add-ons keep for a family, inside its encrypted database."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from sqlalchemy.orm import Session, sessionmaker

__all__ = ["AddonData"]

_NAMES = 40
_KEYS = 100


class AddonData:
    """One add-on's values. Each is JSON: the add-on checks what it saves and who may save it."""

    def __init__(self, sessions: sessionmaker[Session], addon: str) -> None:
        """Keep values under an add-on's name."""
        if not 0 < len(addon) <= _NAMES:
            raise ValueError("That add-on name is too long.")
        self._sessions = sessions
        self._addon = addon

    def get(self, key: str, default: Any = None) -> Any:
        """Return the value saved under a key, or ``default``."""
        import json

        from penzo._db._vault_migrations._tables._currency_tables import _AddonDataRow

        with self._sessions() as session:
            row = session.get(_AddonDataRow, (self._addon, key))
            return default if row is None else json.loads(row.value)

    def set(self, key: str, value: Any) -> None:
        """Save a value under a key, replacing any."""
        import json

        from penzo._db._vault_migrations._tables._currency_tables import _AddonDataRow

        if not 0 < len(key) <= _KEYS:
            raise ValueError("That key is too long.")
        text = json.dumps(value, separators=(",", ":"), allow_nan=False)
        with self._sessions.begin() as session:
            session.merge(_AddonDataRow(addon=self._addon, key=key, value=text))
