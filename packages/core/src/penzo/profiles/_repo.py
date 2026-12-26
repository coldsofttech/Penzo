"""The profiles of one unlocked family."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ._edit import _ProfileEditing
from ._lifecycle import _ProfileLifecycle

if TYPE_CHECKING:
    from datetime import date

    from ._model import Profile, ProfileType, TaxRegion

__all__ = ["Profiles"]


class Profiles(_ProfileEditing, _ProfileLifecycle):
    """The profiles of an unlocked family. Get it from ``FamilySession.profiles``.

    Profiles are an access convention, not a security boundary: everyone who knows the family
    password can read all of the family's data.
    """

    def create(
        self,
        name: str,
        profile_type: ProfileType | str,
        *,
        date_of_birth: date | None = None,
        tax_region: TaxRegion | str | None = None,
        avatar: str = "fox",
    ) -> Profile:
        """Add a profile.

        Args:
            name: The name, unique within the family.
            profile_type: ``adult`` or ``junior``.
            date_of_birth: Needed for a junior, to apply age rules. Optional for an adult.
            tax_region: Defaults to the family's main region.
            avatar: One of ``AVATARS``.

        Returns:
            The new profile.

        Raises:
            ProfileError: If a detail is not allowed.
            DuplicateProfileError: If the name is taken.
            ProfileLimitError: If the plan allows no more profiles of this type.
            ReadOnlyFamilyError: If the plan makes the family read-only.
        """
        from penzo.data import new_id, utc_now
        from penzo.family._validate import _name_key

        from ._model import ProfileType, TaxRegion
        from ._table import _ProfileRow
        from ._validate import (
            _check_avatar,
            _check_choice,
            _check_date_of_birth,
            _clean_profile_name,
        )

        clean = _clean_profile_name(name)
        kind = _check_choice(profile_type, ProfileType, "Type")
        region = tax_region if tax_region is not None else self._family.tax_region
        now = utc_now()
        row = _ProfileRow(
            id=new_id(),
            name=clean,
            name_key=_name_key(clean),
            type=kind,
            avatar=_check_avatar(avatar),
            tax_region=_check_choice(region, TaxRegion, "Tax region"),
            date_of_birth=_check_date_of_birth(date_of_birth, kind),
            created_at=now,
            type_since=now,
        )
        limit = self._limit(kind)
        with self._write() as session:
            session.add(row)
            self._claim_slot(session, kind, limit)
            return self._to_profile(row)

    def get(self, profile_id: str) -> Profile | None:
        """Return a profile, or None when there is none or it was removed."""
        from penzo.data import parse_id

        from ._table import _ProfileRow

        with self._family._sessions()() as session:
            row = session.get(_ProfileRow, parse_id(profile_id))
            if row is None or row.deleted_at is not None:
                return None
            return self._to_profile(row)

    def list(self, *, include_archived: bool = False) -> list[Profile]:
        """Return the profiles, oldest first."""
        from sqlalchemy import select

        from ._table import _ProfileRow

        query = select(_ProfileRow).where(_ProfileRow.deleted_at.is_(None))
        if not include_archived:
            query = query.where(_ProfileRow.archived_at.is_(None))
        with self._family._sessions()() as session:
            rows = session.scalars(query.order_by(_ProfileRow.created_at, _ProfileRow.id))
            return [self._to_profile(row) for row in rows]

    def is_read_only(self, profile_id: str) -> bool:
        """Return whether the plan stops changes to a profile."""
        family_read_only = self._family.read_only
        with self._family._sessions()() as session:
            row = self._row(session, profile_id)
            return family_read_only or not self._writable(session, row, self._limit(row.type))
