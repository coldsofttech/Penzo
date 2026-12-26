"""The institutions a family can use."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ._store import _InstitutionStore

if TYPE_CHECKING:
    from types import EllipsisType

    from penzo.countries import Country

    from ._institution import InstitutionKind
    from ._model import InstitutionInfo

__all__ = ["Institutions"]


class Institutions(_InstitutionStore):
    """The shipped institutions and the family's own. Get it from ``FamilySession.institutions``.

    Everyone can list them; only the admin can change the family's own.
    """

    def list(self) -> list[InstitutionInfo]:
        """Return every institution, shipped and custom, in name order."""
        from ._institution import Institution
        from ._model import InstitutionInfo

        with self._family._sessions()() as session:
            custom = [self._to_info(row) for row in self._rows(session)]
        shipped = [InstitutionInfo(name=member.value, kind=member.kind) for member in Institution]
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
        from penzo.data import new_id, utc_now

        from ._errors import DuplicateInstitutionError
        from ._rules import _check_country, _check_kind, _clean_institution_name
        from ._table import _InstitutionRow

        row = _InstitutionRow(
            id=new_id(),
            created_at=utc_now(),
            name=_clean_institution_name(name),
            kind=_check_kind(kind),
            country=_check_country(country),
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

    def split(self, institution_id: str, into: tuple[str, str], *, default: str) -> None:
        """Replace a custom institution with two others, for example one added as both. Admin only.

        Its accounts, of every profile, move to ``default``. Each owner can then move an account
        to the other one.

        Args:
            institution_id: The custom institution to replace.
            into: The names of two other institutions, shipped or custom.
            default: Which of the two the accounts move to.

        Raises:
            InstitutionError: If the two names or the default are not allowed.
        """
        from penzo.data import utc_now

        from ._errors import InstitutionError

        with self._write() as session:
            row = self._row(session, institution_id)
            known = self._names(session, excluding=row.id)
            names = [known.get(str(name).strip().casefold()) for name in into]
            if len(names) != 2 or None in names or names[0] == names[1]:
                raise InstitutionError("Choose two different banks or companies that exist.")
            chosen = known.get(str(default).strip().casefold())
            if chosen is None or chosen not in names:
                raise InstitutionError("The default must be one of the two banks or companies.")
            self._move_accounts(session, row.name, chosen)
            row.deleted_at = utc_now()
