"""Changing a profile's details."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ._base import _ProfileStore

if TYPE_CHECKING:
    from datetime import date
    from types import EllipsisType

    from ._model import Avatar, Profile, TaxRegion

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
    ) -> Profile:
        """Change several details at once; either all are saved or none.

        A member may change only their own name and avatar.

        Details left out stay as they are. A date of birth cannot be cleared.

        Raises:
            NotAllowedError: If a member changes something else.
            ProfileError: If a detail is not allowed or the profile is not found.
            DuplicateProfileError: If another profile has the new name.
            ReadOnlyProfileError: If the profile is read-only.
        """
        from penzo.family._validate import _name_key

        from ._errors import ReadOnlyProfileError
        from ._model import TaxRegion
        from ._validate import (
            _check_avatar,
            _check_choice,
            _check_date_of_birth,
            _clean_profile_name,
        )

        own_fields = tax_region is ... and date_of_birth is ...
        if profile_id != self._family.profile_id or not own_fields:
            self._family.require_admin()
        with self._write() as session:
            row = self._row(session, profile_id)
            if not self._writable(session, row, self._limit(row.type)):
                raise ReadOnlyProfileError("This profile is read-only on the current plan.")
            if name is not ...:
                row.name = _clean_profile_name(name)
                row.name_key = _name_key(row.name)
            if avatar is not ...:
                row.avatar = _check_avatar(avatar)
            if tax_region is not ...:
                row.tax_region = _check_choice(tax_region, TaxRegion, "Tax region")
            if date_of_birth is not ...:
                row.date_of_birth = _check_date_of_birth(date_of_birth, row.type)
            session.flush()
            return self._to_profile(row)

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
