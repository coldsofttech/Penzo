"""Build a validated profile row."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

    from penzo._db._vault_migrations._tables._profile_tables import _ProfileRow

__all__: list[str] = []


def _new_row(
    name: str,
    profile_type: str,
    *,
    tax_region: str,
    avatar: str,
    date_of_birth: date,
    added_avatars: list[str],
) -> _ProfileRow:
    """Return a new row, or raise ``ProfileError`` when a detail is not allowed."""
    from penzo._db._vault_migrations._tables._profile_tables import _ProfileRow
    from penzo.data._helpers import new_id, utc_now
    from penzo.families._validate import _name_key

    from .._model import ProfileType, TaxRegion
    from .._validate import (
        _check_avatar,
        _check_choice,
        _check_date_of_birth,
        _clean_profile_name,
    )

    clean = _clean_profile_name(name)
    kind = _check_choice(profile_type, ProfileType, "Type")
    now = utc_now()
    return _ProfileRow(
        id=new_id(),
        name=clean,
        name_key=_name_key(clean),
        type=kind,
        avatar=_check_avatar(avatar, added_avatars),
        tax_region=_check_choice(tax_region, TaxRegion, "Tax region"),
        date_of_birth=_check_date_of_birth(date_of_birth, kind),
        created_at=now,
        type_since=now,
    )
