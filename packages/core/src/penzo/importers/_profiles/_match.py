"""Finding the profile for a file."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .._model import ColumnMapping

__all__: list[str] = []


def _profile_mapping(
    columns: list[str], *, country: str, account_type: str, bank: str | None, file_type: str = "csv"
) -> ColumnMapping | None:
    """Return how to read a file with these headings, or None if no profile settles it.

    Profiles of the account's bank are preferred. Without one, those with the same headings
    must agree, and the date and decimal formats are left to be worked out from the file.
    """
    from dataclasses import replace

    from ._load import _bank_key, _profiles

    header = tuple(name.casefold() for name in columns)
    matches = [
        profile
        for profile in _profiles()
        if tuple(name.casefold() for name in profile.header) == header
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
    found = mappings.pop()
    # Name the columns as this file writes them.
    written = dict(zip(header, columns, strict=True))
    fields = ("date", "description", "amount", "debit", "credit", "balance", "transaction_id")
    renamed: dict[str, Any] = {
        field: written[value.casefold()]
        for field in (*fields, "flag")
        if (value := getattr(found, field)) is not None
    }
    return replace(found, **renamed)
