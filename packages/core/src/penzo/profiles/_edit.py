"""Changing a profile's details."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ._base import _ProfileStore

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import date

    from ._model import Profile, TaxRegion
    from ._table import _ProfileRow

__all__: list[str] = []


class _ProfileEditing(_ProfileStore):
    """Mixin for edits. A profile beyond the plan limit is read-only."""

    def rename(self, profile_id: str, name: str) -> Profile:
        """Rename a profile.

        Raises:
            ProfileError: If the name is not allowed or the profile is not found.
            DuplicateProfileError: If another profile has this name.
            ReadOnlyProfileError: If the profile is read-only.
        """
        from penzo.family._validate import _name_key

        from ._validate import _clean_profile_name

        clean = _clean_profile_name(name)

        def _change(row: _ProfileRow) -> None:
            row.name, row.name_key = clean, _name_key(clean)

        return self._edit(profile_id, _change)

    def set_avatar(self, profile_id: str, avatar: str) -> Profile:
        """Choose one of the built-in ``AVATARS``."""
        from ._validate import _check_avatar

        chosen = _check_avatar(avatar)

        def _change(row: _ProfileRow) -> None:
            row.avatar = chosen

        return self._edit(profile_id, _change)

    def set_tax_region(self, profile_id: str, tax_region: TaxRegion | str) -> Profile:
        """Set where the profile pays tax. It is stored for later releases."""
        from ._model import TaxRegion
        from ._validate import _check_choice

        chosen = _check_choice(tax_region, TaxRegion, "Tax region")

        def _change(row: _ProfileRow) -> None:
            row.tax_region = chosen

        return self._edit(profile_id, _change)

    def set_date_of_birth(self, profile_id: str, date_of_birth: date | None) -> Profile:
        """Set the date of birth. It must fit the profile type; a junior must have one."""
        from ._validate import _check_date_of_birth

        def _change(row: _ProfileRow) -> None:
            row.date_of_birth = _check_date_of_birth(date_of_birth, row.type)

        return self._edit(profile_id, _change)

    def _edit(self, profile_id: str, change: Callable[[_ProfileRow], None]) -> Profile:
        """Apply a change to a writable profile."""
        from ._errors import ReadOnlyProfileError

        with self._write() as session:
            row = self._row(session, profile_id)
            if not self._writable(session, row, self._limit(row.type)):
                raise ReadOnlyProfileError("This profile is read-only on the current plan.")
            change(row)
            session.flush()
            return self._to_profile(row)
