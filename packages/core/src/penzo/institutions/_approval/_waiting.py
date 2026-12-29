"""Which bank and company names wait for the admin."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import datetime

    from sqlalchemy.orm import Session

    from penzo._db._vault_migrations._tables._institution_tables import _InstitutionRow
    from penzo.families import FamilySession

    from .._model import PendingInstitution

__all__: list[str] = []


def _added_row(rows: list[_InstitutionRow], name: str) -> _InstitutionRow | None:
    """Return the institution of this name that was added and not yet approved."""
    wanted = name.casefold()
    for row in rows:
        if row.owner_id is not None and not row.dismissed and row.name.casefold() == wanted:
            return row
    return None


def _waiting_names(
    session: Session, family: FamilySession, rows: list[_InstitutionRow], names: dict[str, str]
) -> list[PendingInstitution]:
    """Return added institutions not yet approved and typed names not listed, newest first."""
    from sqlalchemy import select

    from penzo._db._vault_migrations._tables._institution_tables import _DismissedNameRow
    from penzo._db._vault_migrations._tables._ledger_tables import _AccountRow
    from penzo._db._vault_migrations._tables._profile_tables import _ProfileRow
    from penzo.countries import Country

    from .._model import PendingInstitution

    known = set(names)
    known.update(session.scalars(select(_DismissedNameRow.name_key)))
    found: dict[str, tuple[str, set[str], set[str], datetime]] = {}
    for row in rows:
        if row.owner_id is None or row.dismissed:
            continue
        owner = session.get(_ProfileRow, row.owner_id)
        known.discard(row.name.casefold())
        found[row.name.casefold()] = (
            row.name,
            set() if row.country is None else {row.country},
            set() if owner is None else {owner.name},
            row.created_at,
        )
    query = (
        select(
            _AccountRow.institution,
            _AccountRow.country,
            _AccountRow.created_at,
            _ProfileRow.name,
        )
        .join(_ProfileRow, _ProfileRow.id == _AccountRow.profile_id)
        .where(
            _AccountRow.institution.is_not(None),
            _AccountRow.deleted_at.is_(None),
            _ProfileRow.deleted_at.is_(None),
        )
        .order_by(_AccountRow.created_at)
    )
    me = session.get(_ProfileRow, family.profile_id)
    mine = None if me is None else me.name
    for typed, country, added, profile in session.execute(query):
        name = (typed or "").strip()
        key = name.casefold()
        if key and key not in known:
            entry = found.setdefault(key, (name, set(), set(), added))
            entry[1].add(country)
            entry[2].add(profile)
    waiting = [
        PendingInstitution(
            name,
            tuple(Country(code) for code in sorted(countries)),
            tuple(sorted(profiles, key=str.casefold)),
            added,
            mine if mine in profiles else None,
        )
        for name, countries, profiles, added in found.values()
    ]
    return sorted(waiting, key=lambda each: each.added_at, reverse=True)
