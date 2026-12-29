"""Resolving which columns hold what: saved format, bank profile, detection, then asking."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from penzo.accounts import Account
    from penzo.families import FamilySession

    from .._model import ColumnMapping
    from .._shared import _Table

__all__: list[str] = []


def _resolve(
    family: FamilySession,
    account: Account,
    table: _Table,
    file_type: str,
    sample_rows: int,
) -> tuple[ColumnMapping, str, str | None]:
    """Return the mapping, where it came from, and the saved format's ID if it was one.

    Raises:
        MappingRequiredError: If the columns have to be chosen.
    """
    from dataclasses import replace

    from .._errors import MappingRequiredError
    from .._format._match import _saved_layout
    from .._profiles._match import _profile_mapping
    from ._detect import _detect

    saved = _saved_layout(
        family,
        table.columns,
        bank=account.institution,
        account_type=account.type.value,
        file_type=file_type,
    )
    if saved:
        return saved[1], "saved", saved[0]
    profile = _profile_mapping(
        table.columns,
        country=str(account.country),
        account_type=account.type.value,
        bank=account.institution,
        file_type=file_type,
        added=family._families._addon_entries("statement_profiles"),
    )
    if profile:
        return profile, "profile", None
    detected = _detect(table.columns)
    if detected:
        # A PDF often prints a day's date once, above all its rows.
        filled = replace(detected, fill_dates=detected.fill_dates or file_type == "pdf")
        return filled, "detected", None
    raise MappingRequiredError(
        "Choose which columns hold the date, description and amount.",
        table.columns,
        [cells for _, cells in table.rows[:sample_rows]],
    )
