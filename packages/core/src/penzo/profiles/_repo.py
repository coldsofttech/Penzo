"""The profiles of one logged in family."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ._changes._edit import _ProfileEditing
from ._changes._lifecycle import _ProfileLifecycle

if TYPE_CHECKING:
    from datetime import date

    from ._model import Avatar, Profile, ProfileType, TaxRegion

__all__ = ["Profiles"]


class Profiles(_ProfileEditing, _ProfileLifecycle):
    """The profiles of a logged in family. Get it from ``FamilySession.profiles``.

    Admin rights are enforced by Penzo, not by encryption: every profile's password opens the
    same database.
    """

    def create(
        self,
        name: str,
        profile_type: ProfileType | str,
        *,
        date_of_birth: date,
        tax_region: TaxRegion | str | None = None,
        avatar: Avatar | str = "star",
    ) -> Profile:
        """Add a profile. Admin only.

        Args:
            name: The name, unique within the family.
            profile_type: ``adult`` or ``junior``.
            date_of_birth: Used to apply age rules: a junior is under 18, an adult is not.
            tax_region: Defaults to the family's main region.
            avatar: One of the ``Avatar`` values.

        Returns:
            The new profile.

        Raises:
            ProfileError: If a detail is not allowed.
            DuplicateProfileError: If the name is taken.
            ProfileLimitError: If the plan allows no more profiles of this type.
            ReadOnlyFamilyError: If the plan makes the family read-only.
        """
        from ._changes._new import _new_row
        from ._validate import _check_avatar_plan

        self._family.require_admin()
        region = tax_region if tax_region is not None else self._family.tax_region
        row = _new_row(
            name,
            profile_type,
            date_of_birth=date_of_birth,
            tax_region=region,
            avatar=avatar,
            added_avatars=self._family._families._added_avatars(),
        )
        _check_avatar_plan(row.avatar, self._family._families.locked_avatars())
        limit = self._limit(row.type)
        with self._write() as session:
            session.add(row)
            self._claim_slot(session, row.type, limit)
            return self._to_profile(row)

    def reset_password(self, profile_id: str) -> str:
        """Give a member a new temporary password, to be shown once. Admin only.

        It is also how a new profile gets its first password.

        Raises:
            NotAllowedError: If the signed-in profile is not the admin.
            ProfileError: If the profile is the admin's own, archived or not found.
        """
        from penzo._crypto._temporary import _new_temporary_password

        from ._errors import ProfileError

        self._family.require_admin()
        with self._family._sessions()() as session:
            row = self._row(session, profile_id)
        if row.id == self._family.profile_id:
            raise ProfileError("Change your own password in settings.")
        if row.archived_at is not None:
            raise ProfileError("Restore the profile first.")
        password = _new_temporary_password()
        self._family._set_temporary_password(row.id, password)
        return password

    def get(self, profile_id: str) -> Profile | None:
        """Return a profile, or None when there is none or it was removed."""
        from penzo._db._vault_migrations._tables._profile_tables import _ProfileRow
        from penzo.data._helpers import parse_id

        with self._family._sessions()() as session:
            row = session.get(_ProfileRow, parse_id(profile_id))
            if row is None or row.deleted_at is not None:
                return None
            return self._to_profile(row)

    def list(self, *, include_archived: bool = False) -> list[Profile]:
        """Return the profiles, oldest first."""
        from sqlalchemy import select

        from penzo._db._vault_migrations._tables._profile_tables import _ProfileRow

        query = select(_ProfileRow).where(_ProfileRow.deleted_at.is_(None))
        if not include_archived:
            query = query.where(_ProfileRow.archived_at.is_(None))
        with self._family._sessions()() as session:
            rows = session.scalars(query.order_by(_ProfileRow.created_at, _ProfileRow.id))
            return [self._to_profile(row) for row in rows]

    def has_free_slot(self, profile_type: str) -> bool:
        """Return whether the plan allows another active profile of a type."""
        limit = self._limit(profile_type)
        if limit is None:
            return True
        with self._family._sessions()() as session:
            return self._active_of_type(session, profile_type) < limit

    def is_read_only(self, profile_id: str) -> bool:
        """Return whether the plan stops changes to a profile."""
        family_read_only = self._family.read_only
        with self._family._sessions()() as session:
            row = self._row(session, profile_id)
            return family_read_only or not self._writable(session, row, self._limit(row.type))
