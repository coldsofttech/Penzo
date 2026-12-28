"""Reading, keeping and forgetting an account's statement password."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from penzo.family._session import FamilySession

__all__: list[str] = []


def _remembered(family: FamilySession, account_id: str) -> str | None:
    from penzo._db._vault_migrations._tables._passwords import _PasswordRow

    with family._sessions()() as db:
        row = db.get(_PasswordRow, account_id)
        return None if row is None else row.password


def _remember(family: FamilySession, account_id: str, password: str) -> None:
    from penzo._db._vault_migrations._tables._passwords import _PasswordRow

    with family._sessions().begin() as db:
        db.merge(_PasswordRow(account_id=account_id, password=password))


def _forget(family: FamilySession, account_id: str) -> None:
    from sqlalchemy import delete

    from penzo._db._vault_migrations._tables._passwords import _PasswordRow

    with family._sessions().begin() as db:
        db.execute(delete(_PasswordRow).where(_PasswordRow.account_id == account_id))
