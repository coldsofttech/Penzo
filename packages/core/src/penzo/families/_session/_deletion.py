"""Deleting the whole family."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, cast

if TYPE_CHECKING:
    from collections.abc import Callable

    from sqlalchemy.orm import Session

    from ._core import FamilySession

__all__: list[str] = []


class _SessionDeletion:
    """The part of ``FamilySession`` that erases the family."""

    if TYPE_CHECKING:

        def _rewrap(
            self, password: str, change: Callable[[Any], object], own: bool = False
        ) -> None: ...

    def profiles_blocking_deletion(self) -> tuple[str, ...]:
        """Return the names of the profiles to delete permanently before the family. Admin only."""
        from sqlalchemy import select

        from penzo._db._vault_migrations._tables._profile_tables import _ProfileRow

        family = cast("FamilySession", self)
        family.require_admin()
        query = select(_ProfileRow.name).where(
            _ProfileRow.id != family.profile_id, _ProfileRow.deleted_at.is_(None)
        )
        with family._sessions()() as session:
            return tuple(session.scalars(query.order_by(_ProfileRow.created_at)))

    def delete_family(self, password: str) -> None:
        """Permanently erase the family and its data, and log out. This cannot be undone.

        Args:
            password: The family password.

        Raises:
            NotAllowedError: If the signed-in profile is not the admin.
            FamilyHasProfilesError: While any other profile exists, active or archived.
            InvalidCredentialsError: If the password is wrong.
        """
        from .._errors import FamilyHasProfilesError

        family = cast("FamilySession", self)
        others = self.profiles_blocking_deletion()
        if others:
            raise FamilyHasProfilesError(
                f"Permanently delete these profiles first: {', '.join(others)}."
            )
        self._rewrap(password, _forget)
        folder = family._families._folder
        vault = family._families._vault_path(family.family.id)
        family.logout()
        _remove_files(vault, folder / "statements" / str(family.family.id))


def _forget(row: Any) -> None:
    """Delete a family and its sign-ins from the index. Its key goes with it."""
    from sqlalchemy import delete, select
    from sqlalchemy.orm import object_session

    from penzo._db._migrations._tables._family_tables import _FamilyRow
    from penzo._db._migrations._tables._sign_in_tables import _SignInRow

    session = cast("Session", object_session(row))
    session.execute(delete(_SignInRow).where(_SignInRow.family_id == row.id))
    was_primary = row.is_primary
    session.delete(row)
    session.flush()
    if was_primary:
        oldest = session.scalar(
            select(_FamilyRow)
            .where(_FamilyRow.deleted_at.is_(None))
            .order_by(_FamilyRow.created_at)
            .limit(1)
        )
        if oldest is not None:
            oldest.is_primary = True


def _remove_files(vault: Any, statements: Any) -> None:
    """Delete the family's database and kept statements.

    The index row is already gone, so a file another program holds open is left unreadable
    rather than reported: nothing can open it without the key.
    """
    import logging
    import shutil

    for path in (vault, *(vault.with_name(vault.name + end) for end in ("-journal", "-wal"))):
        try:
            path.unlink(missing_ok=True)
        except OSError:
            logging.getLogger(__name__).warning("Could not delete a family data file")
    shutil.rmtree(statements, ignore_errors=True)
