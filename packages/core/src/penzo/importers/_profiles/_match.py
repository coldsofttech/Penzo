"""Finding the profile for a file."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import Any

    from .._model import ColumnMapping

__all__: list[str] = []


def _profile_mapping(
    columns: list[str],
    *,
    country: str,
    account_type: str,
    bank: str | None,
    file_type: str = "csv",
    added: list[dict[str, Any]] | None = None,
) -> ColumnMapping | None:
    """Return how to read a file with these headings, or None if no profile settles it.

    ``added`` holds the profile files add-ons give, read along with Penzo's own.
    Profiles of the account's bank are preferred. Without one, those with the same headings
    must agree, and the date and decimal formats are left to be worked out from the file.
    """
    from dataclasses import replace

    from .._shared._columns import _renamed, _same_headings
    from ._load import _added_profiles, _bank_key, _profiles

    matches = [
        profile
        for profile in (*_profiles(), *_added_profiles(added or []))
        if _same_headings(profile.header, columns)
        and profile.country == country
        and profile.file_type == file_type
        and account_type in profile.account_types
    ]
    key = _bank_key(bank or "")
    named = [profile for profile in matches if key in profile.banks]
    mappings = {
        profile.mapping if named else replace(profile.mapping, date_format=None, decimal=None)
        for profile in named or matches
    }
    if len(mappings) != 1:
        return None
    return _renamed(mappings.pop(), columns)
