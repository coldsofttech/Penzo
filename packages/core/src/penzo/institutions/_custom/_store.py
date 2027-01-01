"""Reading custom institutions and the rules every change shares."""

from __future__ import annotations

from contextlib import contextmanager
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Generator

    from sqlalchemy.orm import Session

    from penzo._db._vault_migrations._tables._institution_tables import _InstitutionRow
    from penzo.families import FamilySession

    from .._model import InstitutionInfo

__all__: list[str] = []


class _InstitutionStore:
    """Base of ``Institutions``: access to the family's database."""

    def __init__(self, family: FamilySession) -> None:
        self._family = family

    @contextmanager
    def _write(self) -> Generator[Session]:
        """Open a transaction for a change. Only the admin may make one."""
        from penzo.families import ReadOnlyFamilyError

        self._family.require_admin()
        if self._family.read_only:
            raise ReadOnlyFamilyError("This family is read-only on the current plan.")
        with self._family._sessions().begin() as session:
            yield session

    def _rows(self, session: Session) -> list[_InstitutionRow]:
        """Return the custom institutions that have not been deleted."""
        from sqlalchemy import select

        from penzo._db._vault_migrations._tables._institution_tables import _InstitutionRow

        return list(
            session.scalars(select(_InstitutionRow).where(_InstitutionRow.deleted_at.is_(None)))
        )

    def _row(self, session: Session, institution_id: str) -> _InstitutionRow:
        from penzo._db._vault_migrations._tables._institution_tables import _InstitutionRow
        from penzo.data._helpers import parse_id

        from .._errors import InstitutionNotFoundError

        row = session.get(_InstitutionRow, parse_id(institution_id))
        if row is None or row.deleted_at is not None:
            raise InstitutionNotFoundError("Bank or company not found.")
        return row

    def _names(self, session: Session, excluding: str | None = None) -> dict[str, str]:
        """Return every institution name in use, keyed without regard to case."""
        from .._institution import Institution
        from ._plan import _added

        names = [member.value for member in Institution]
        names += [info.name for info, _ in _added(self._family)]
        names += [row.name for row in self._rows(session) if row.id != excluding]
        return {name.casefold(): name for name in names}

    def _add(self, session: Session, row: _InstitutionRow, limit: int | None) -> None:
        """Add a custom institution, refusing one more than the plan allows."""
        session.add(row)
        session.flush()
        if limit is not None and len(self._rows(session)) > limit:
            from .._errors import InstitutionLimitError

            raise InstitutionLimitError(
                f"Free allows {limit} custom banks and companies; Pro allows more."
            )

    def _move_accounts(self, session: Session, old: str, new: str) -> None:
        """Give the accounts and statement formats at one institution its new name."""
        from sqlalchemy import select

        from penzo._db._vault_migrations._tables._format_tables import _FormatRow
        from penzo._db._vault_migrations._tables._ledger_tables import _AccountRow

        for saved in session.scalars(select(_FormatRow).where(_FormatRow.institution.is_not(None))):
            if saved.institution and saved.institution.casefold() == old.casefold():
                saved.institution = new
        query = select(_AccountRow).where(_AccountRow.institution.is_not(None))
        for account in session.scalars(query):
            if account.institution and account.institution.casefold() == old.casefold():
                account.institution = new

    @staticmethod
    def _new_row(
        name: str, kind: str, country: str | None, owner_id: str | None = None
    ) -> _InstitutionRow:
        from penzo._db._vault_migrations._tables._institution_tables import _InstitutionRow
        from penzo.data._helpers import new_id, utc_now

        return _InstitutionRow(
            id=new_id(),
            created_at=utc_now(),
            name=name,
            kind=kind,
            country=country,
            owner_id=owner_id,
            dismissed=False,
        )

    @staticmethod
    def _to_info(row: _InstitutionRow) -> InstitutionInfo:
        from penzo.countries import Country

        from .._institution import InstitutionKind
        from .._model import InstitutionInfo

        country = None if row.country is None else Country(row.country)
        return InstitutionInfo(
            name=row.name,
            kind=InstitutionKind(row.kind),
            country=country,
            countries=() if country is None else (country,),
            id=row.id,
            shared=row.owner_id is None,
        )
