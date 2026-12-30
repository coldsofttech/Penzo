"""Archiving, removing and converting profiles. Nothing is ever erased."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ._base import _ProfileStore

if TYPE_CHECKING:
    from datetime import date

    from .._model import Profile

__all__: list[str] = []


class _ProfileLifecycle(_ProfileStore):
    """Mixin for changes to whether a profile counts, exists, or is a junior."""

    def archive(self, profile_id: str) -> Profile:
        """Archive a profile, for example someone who has moved out. It stops using a slot."""
        from penzo.data import utc_now

        self._family.require_admin()
        with self._write() as session:
            row = self._row(session, profile_id)
            self._check_not_admin(row)
            row.archived_at = row.archived_at or utc_now()
            return self._to_profile(row)

    def unarchive(self, profile_id: str) -> Profile:
        """Bring back an archived profile.

        Raises:
            ProfileLimitError: If there is no free slot for its type.
        """
        self._family.require_admin()
        with self._write() as session:
            row = self._row(session, profile_id)
            if row.archived_at is not None:
                row.archived_at = None
                self._claim_slot(session, row.type, self._limit(row.type))
            return self._to_profile(row)

    def remove(
        self,
        profile_id: str,
        *,
        transfer_accounts_to: str | None = None,
        delete_accounts: bool = False,
    ) -> None:
        """Remove a profile. It is marked removed, and its name can be used again.

        Args:
            profile_id: The profile to remove.
            transfer_accounts_to: Another active profile to take its accounts.
            delete_accounts: Delete its accounts instead.

        Raises:
            ProfileHasAccountsError: If it has accounts and neither choice was made.
        """
        from penzo.accounts._changes._removal import _settle
        from penzo.data import utc_now
        from penzo.statements._keep import _discard_unused

        self._family.require_admin()
        with self._write() as session:
            row = self._row(session, profile_id)
            self._check_not_admin(row)
            _settle(session, row.id, transfer_accounts_to, delete_accounts)
            row.deleted_at = utc_now()
        if delete_accounts:
            _discard_unused(self._family)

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

        from penzo.data import utc_now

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
