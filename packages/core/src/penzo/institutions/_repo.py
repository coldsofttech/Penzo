"""The institutions a family can use."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ._pending import _PendingInstitutions

if TYPE_CHECKING:
    from types import EllipsisType

    from penzo.countries import Country

    from ._institution import InstitutionKind
    from ._model import InstitutionInfo

__all__ = ["Institutions"]


class Institutions(_PendingInstitutions):
    """The shipped institutions and the family's own. Get it from ``FamilySession.institutions``.

    Everyone can list them; only the admin can change the family's own.
    """

    def list(self) -> list[InstitutionInfo]:
        """Return every institution, shipped and custom, in name order."""
        from ._institution import Institution
        from ._model import InstitutionInfo

        with self._family._sessions()() as session:
            custom = [self._to_info(row) for row in self._rows(session)]
        shipped = [
            InstitutionInfo(name=member.value, kind=member.kind, countries=member.countries)
            for member in Institution
        ]
        return sorted(shipped + custom, key=lambda info: info.name.casefold())

    def create(
        self, name: str, kind: InstitutionKind | str, *, country: Country | str | None = None
    ) -> InstitutionInfo:
        """Add an institution that is missing from the list. Admin only.

        Raises:
            InstitutionError: If a detail is not allowed.
            DuplicateInstitutionError: If an institution already has this name.
            NotAllowedError: If the signed-in profile is not the admin.
        """
        from ._errors import DuplicateInstitutionError
        from ._rules import _check_country, _check_kind, _clean_institution_name

        row = self._new_row(
            _clean_institution_name(name), _check_kind(kind), _check_country(country)
        )
        with self._write() as session:
            if row.name.casefold() in self._names(session):
                raise DuplicateInstitutionError("A bank or company with this name already exists.")
            session.add(row)
        return self._to_info(row)

    def update(
        self,
        institution_id: str,
        *,
        name: str | EllipsisType = ...,
        kind: InstitutionKind | str | EllipsisType = ...,
        country: Country | str | EllipsisType | None = ...,
    ) -> InstitutionInfo:
        """Change a custom institution. Accounts using it follow a new name. Admin only.

        Details left out stay as they are.

        Raises:
            InstitutionNotFoundError: If there is no such custom institution.
            DuplicateInstitutionError: If another institution has the new name.
        """
        from ._errors import DuplicateInstitutionError
        from ._rules import _check_country, _check_kind, _clean_institution_name

        with self._write() as session:
            row = self._row(session, institution_id)
            if name is not ...:
                new = _clean_institution_name(name)
                if new.casefold() in self._names(session, excluding=row.id):
                    raise DuplicateInstitutionError(
                        "A bank or company with this name already exists."
                    )
                self._move_accounts(session, row.name, new)
                row.name = new
            if kind is not ...:
                row.kind = _check_kind(kind)
            if country is not ...:
                row.country = _check_country(country)
        return self._to_info(row)

    def delete(self, institution_id: str) -> None:
        """Delete a custom institution. Accounts keep its name as typed text. Admin only."""
        from penzo.data import utc_now

        with self._write() as session:
            self._row(session, institution_id).deleted_at = utc_now()
