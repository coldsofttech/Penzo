"""Changing a profile's details."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ._base import _ProfileStore

if TYPE_CHECKING:
    from datetime import date
    from types import EllipsisType

    from penzo._db._vault_migrations._tables._profile_tables import _ProfileRow

    from .._model import Avatar, Profile, TaxRegion

__all__: list[str] = []


class _ProfileEditing(_ProfileStore):
    """Mixin for edits. A profile beyond the plan limit is read-only."""

    def update(
        self,
        profile_id: str,
        *,
        name: str | EllipsisType = ...,
        avatar: str | EllipsisType = ...,
        tax_region: TaxRegion | str | EllipsisType = ...,
        date_of_birth: date | EllipsisType = ...,
        become_adult: bool = False,
    ) -> Profile:
        """Change several details at once; either all are saved or none.

        A member may change only their own name and avatar; an adult may also change their
        own tax region and date of birth.

        Details left out stay as they are. A date of birth cannot be cleared.
        ``become_adult`` makes a junior who is 18 or over an adult, if a place is free.

        Raises:
            NotAllowedError: If a member changes something else.
            ProfileError: If a detail is not allowed or the profile is not found.
            DuplicateProfileError: If another profile has the new name.
            ReadOnlyProfileError: If the profile is read-only.
            ProfileLimitError: If ``become_adult`` and the plan has no free adult place.
        """
        from penzo.families._validate import _name_key

        from .._errors import ReadOnlyProfileError
        from .._model import TaxRegion
        from .._validate import (
            _check_avatar,
            _check_avatar_plan,
            _check_choice,
            _check_date_of_birth,
            _clean_profile_name,
        )

        own = profile_id == self._family.profile_id and not become_adult
        if not own:
            self._family.require_admin()
        adult_only = tax_region is not ... or date_of_birth is not ...
        with self._write() as session:
            row = self._row(session, profile_id)
            if own and adult_only and row.type != "adult":
                self._family.require_admin()
            if not self._writable(session, row, self._limit(row.type)):
                raise ReadOnlyProfileError("This profile is read-only on the current plan.")
            if name is not ...:
                row.name = _clean_profile_name(name)
                row.name_key = _name_key(row.name)
            # The current one is kept as it is, even if its add-on has gone.
            if avatar is not ... and str(avatar) != row.avatar:
                chosen = _check_avatar(avatar, self._family._families._added_avatars())
                _check_avatar_plan(chosen, self._family._families.locked_avatars())
                row.avatar = chosen
            if tax_region is not ...:
                row.tax_region = _check_choice(tax_region, TaxRegion, "Tax region")
            if become_adult:
                self._grow_up(row, date_of_birth)
            if date_of_birth is not ...:
                row.date_of_birth = _check_date_of_birth(date_of_birth, row.type)
            if become_adult:
                self._claim_slot(session, row.type, self._limit(row.type))
            session.flush()
            return self._to_profile(row)

    def _grow_up(self, row: _ProfileRow, date_of_birth: date | EllipsisType) -> None:
        """Turn a junior into an adult, checking the new or stored date of birth."""
        from penzo.data._helpers import utc_now

        from .._errors import ProfileError
        from .._validate import _check_date_of_birth

        if row.type != "junior":
            raise ProfileError("Only a junior can become an adult.")
        born = row.date_of_birth if date_of_birth is ... else date_of_birth
        _check_date_of_birth(born, "adult")
        row.type, row.type_since = "adult", utc_now()

    def rename(self, profile_id: str, name: str) -> Profile:
        """Rename a profile. See ``update``."""
        return self.update(profile_id, name=name)

    def set_avatar(self, profile_id: str, avatar: Avatar | str) -> Profile:
        """Choose one of the built-in ``Avatar`` values."""
        return self.update(profile_id, avatar=avatar)

    def set_tax_region(self, profile_id: str, tax_region: TaxRegion | str) -> Profile:
        """Set where the profile pays tax. It is stored for later releases."""
        return self.update(profile_id, tax_region=tax_region)

    def set_date_of_birth(self, profile_id: str, date_of_birth: date) -> Profile:
        """Set the date of birth. It must fit the profile type."""
        return self.update(profile_id, date_of_birth=date_of_birth)
