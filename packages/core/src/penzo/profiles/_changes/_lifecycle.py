"""Archiving, restoring, permanently deleting and converting profiles."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ._base import _ProfileStore

if TYPE_CHECKING:
    from datetime import date

    from .._model import Profile

__all__: list[str] = []


class _ProfileLifecycle(_ProfileStore):
    """Mixin for changes to whether a profile counts, exists, or is a junior."""

    def archive(self, profile_id: str, password: str | None = None) -> Profile:
        """Archive a profile, which is the first step of deleting it. Nothing is erased.

        The admin may archive any other profile, and an adult their own. It stops using a slot
        and cannot sign in until it is restored.

        Args:
            profile_id: The profile to archive.
            password: An adult archiving their own profile must give their password.

        Raises:
            InvalidCredentialsError: If the password for your own profile is missing or wrong.
            NotAllowedError: If the signed-in profile may not archive this one.
            ProfileError: If it is the admin.
        """
        from penzo.data._helpers import utc_now

        self._family._check_ready()
        with self._write() as session:
            row = self._row(session, profile_id)
            # An adult may leave by themselves; anything else is for the admin.
            if row.id != self._family.profile_id or self._family.is_admin or row.type != "adult":
                self._family.require_admin()
                self._check_not_admin(row)
            else:
                # Only checks the password: nothing about the sign-in is changed.
                self._family._rewrap(password or "", lambda _: None, own=True)
            row.archived_at = row.archived_at or utc_now()
            return self._to_profile(row)

    def unarchive(self, profile_id: str) -> tuple[Profile, str | None]:
        """Bring back an archived profile, with a new temporary password. Admin only.

        The old password stops working, and the member chooses their own when they next sign in.

        Returns:
            The profile, and the temporary password to be shown once. The password is None when
            the profile was not archived, as nothing changes then.

        Raises:
            ProfileLimitError: If there is no free slot for its type.
        """
        self._family.require_admin()
        password = None
        with self._write() as session:
            row = self._row(session, profile_id)
            if row.archived_at is not None:
                from penzo._crypto._temporary import _new_temporary_password

                row.archived_at = None
                self._claim_slot(session, row.type, self._limit(row.type))
                password = _new_temporary_password()
                # Set before the restore is saved, so a failure leaves the profile archived.
                self._family._set_temporary_password(row.id, password)
            return self._to_profile(row), password

    def remove(
        self,
        profile_id: str,
        *,
        transfer_accounts_to: str | None = None,
        delete_accounts: bool = False,
    ) -> None:
        """Permanently delete an archived profile. This cannot be undone. Admin only.

        Its details, and everything only it could see, are erased.

        Args:
            profile_id: The archived profile to delete.
            transfer_accounts_to: Another active profile to take its accounts.
            delete_accounts: Erase its accounts instead.

        Raises:
            ProfileError: If the profile is not archived.
            ProfileHasAccountsError: If it has accounts and neither choice was made.
        """
        from penzo.accounts._changes._removal import _settle
        from penzo.data._helpers import parse_id
        from penzo.statements._keep import _discard_unused

        from .._errors import ProfileError
        from ._erase import _compact, _erase

        self._family.require_admin()
        with self._write() as session:
            row = self._row(session, profile_id)
            self._check_not_admin(row)
            if row.archived_at is None:
                raise ProfileError("Archive the profile before deleting it permanently.")
            _settle(session, row.id, transfer_accounts_to, delete_accounts)
            heir = None if transfer_accounts_to is None else parse_id(transfer_accounts_to)
            _erase(session, row.id, heir)
        _discard_unused(self._family)
        _compact(self._family)

    def due_for_adulthood(self, on: date | None = None) -> list[Profile]:
        """Return juniors who are 18 or over on a date (today by default), to offer conversion."""
        from datetime import date as date_type

        from sqlalchemy import select

        from penzo._db._vault_migrations._tables._profile_tables import _ProfileRow

        from .._validate import _age, _age_rules

        day = on or date_type.today()
        with self._family._sessions()() as session:
            rows = session.scalars(
                select(_ProfileRow)
                .where(
                    _ProfileRow.type == "junior",
                    _ProfileRow.archived_at.is_(None),
                    _ProfileRow.deleted_at.is_(None),
                )
                .order_by(_ProfileRow.created_at)
            )
            profiles = [self._to_profile(row) for row in rows]
        adult_age = _age_rules()["adult_age"]
        return [
            p
            for p in profiles
            if p.date_of_birth
            and p.date_of_birth <= day
            and _age(p.date_of_birth, day) >= adult_age
        ]

    def convert_to_adult(self, profile_id: str) -> Profile:
        """Make an 18 year old junior an adult.

        This always succeeds. With no free adult slot the profile becomes read-only until one
        frees up or the plan changes.

        Raises:
            ProfileError: If the profile is not a junior of 18 or over.
        """
        from datetime import date

        from penzo.data._helpers import utc_now

        from .._errors import ProfileError
        from .._validate import _age, _age_rules

        self._family.require_admin()
        with self._write() as session:
            row = self._row(session, profile_id)
            born = row.date_of_birth
            adult_age = _age_rules()["adult_age"]
            if row.type != "junior" or born is None or _age(born, date.today()) < adult_age:
                raise ProfileError(f"Only a junior who is {adult_age} or over can become an adult.")
            row.type, row.type_since = "adult", utc_now()
            return self._to_profile(row)
