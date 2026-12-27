"""Saved column mappings, so a bank's columns are set up once."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import builtins
    from collections.abc import Sequence

    from sqlalchemy.orm import Session

    from penzo.family._session import FamilySession

    from .._model import ColumnMapping, StatementFormat
    from .._table import _FormatRow

__all__ = ["StatementFormats"]


class StatementFormats:
    """The family's saved statement formats. Get it from ``Importers.formats``.

    A format may be for one bank, one account type, both or neither. Every profile can use them.
    A junior cannot create one; only its creator or the admin can change or delete it.
    """

    def __init__(self, family: FamilySession) -> None:
        self._family = family

    def can_save(self) -> bool:
        """Say whether the signed-in profile may create formats: juniors may not."""
        from penzo.profiles._table import _ProfileRow

        with self._family._sessions()() as db:
            row = db.get(_ProfileRow, self._family.profile_id)
            return row is None or row.type != "junior"

    def list(self, account_id: str) -> list[StatementFormat]:
        """Return the formats for the account's bank and type, and the generic ones, by name.

        Raises:
            AccountNotFoundError: If the profile has no such account.
            ReadOnlyAccountError: If the account is read-only.
        """
        bank, kind = self._bank_and_type(account_id)
        with self._family._sessions()() as db:
            return [
                self._format(row)
                for row in self._rows(db)
                if row.institution in (None, bank) and row.account_type in (None, kind)
            ]

    def all(self) -> builtins.list[StatementFormat]:
        """Return every format in the family, by name. Only the admin can."""
        self._family.require_admin()
        with self._family._sessions()() as db:
            return [self._format(row) for row in self._rows(db)]

    def save(
        self,
        account_id: str,
        name: str,
        mapping: ColumnMapping,
        columns: Sequence[str],
        *,
        institution: str | None = None,
        account_type: str | None = None,
        file_type: str = "csv",
    ) -> StatementFormat:
        """Save a mapping, replacing the format with the same name, bank and type.

        It is for the given bank and account type; without one, for any. ``account_id`` is the
        account whose statement it was set up with.
        The date format and decimal separator are not kept: each file's own are worked out.

        Raises:
            StatementError: If the name or columns are not valid, or the profile may not do this.
        """
        import json
        from dataclasses import asdict, replace

        from penzo.data import new_id, utc_now

        from ..._config import _IMPORTERS_FILE, _load_table
        from .._errors import StatementError
        from .._normalise import _check_mapping
        from .._table import _FormatRow
        from ._checks import _account_kind, _check_file_type, _format_name

        name = _format_name(name)
        headings = [str(column) for column in columns]
        max_columns = _load_table(_IMPORTERS_FILE, "formats")["max_columns"]
        if len(headings) > max_columns or any(len(column) > 500 for column in headings):
            raise StatementError("The file has too many or too long column headings to save.")
        _check_mapping(mapping, headings)
        kept = replace(mapping, date_format=None, decimal=None)
        self._bank_and_type(account_id)  # Only a profile that can read the account may save.
        bank = " ".join((institution or "").split()) or None
        if bank is not None and len(bank) > 60:
            raise StatementError("A bank name has up to 60 characters.")
        kind = _account_kind(account_type)
        _check_file_type(file_type)
        if not self.can_save():
            raise StatementError("A junior cannot save statement formats.")
        with self._family._sessions().begin() as db:
            same = [
                row
                for row in self._rows(db)
                if (row.name.casefold(), row.institution, row.account_type, row.file_type)
                == (name.casefold(), bank, kind, file_type)
            ]
            if same:
                row = same[0]
                if not self._editable(row):
                    raise StatementError("Another profile's format has this name. Choose another.")
            else:
                row = _FormatRow(
                    id=new_id(),
                    created_at=utc_now(),
                    created_by=self._family.profile_id or "",
                    institution=bank,
                    account_type=kind,
                    file_type=file_type,
                )
                db.add(row)
            row.name = name
            row.columns = json.dumps(headings)
            row.mapping = json.dumps(asdict(kept))
            return self._format(row)

    def rename(self, format_id: str, name: str) -> StatementFormat:
        """Give a format another name.

        Raises:
            StatementError: If the name is not valid, there is no such format, or the profile
                may not change it.
        """
        from ._checks import _format_name

        name = _format_name(name)
        with self._family._sessions().begin() as db:
            row = self._owned(db, format_id)
            row.name = name
            return self._format(row)

    def delete(self, format_id: str) -> None:
        """Delete a format.

        Raises:
            StatementError: If there is no such format, or the profile may not delete it.
        """
        from penzo.data import utc_now

        with self._family._sessions().begin() as db:
            self._owned(db, format_id).deleted_at = utc_now()

    def _owned(self, db: Session, format_id: str) -> _FormatRow:
        from .._errors import StatementError
        from .._table import _FormatRow

        row = db.get(_FormatRow, format_id)
        if row is None or row.deleted_at is not None:
            raise StatementError("There is no such statement format.")
        if not self._editable(row):
            raise StatementError("Only the creator or the admin can change this format.")
        return row

    def _bank_and_type(self, account_id: str) -> tuple[str | None, str]:
        from .._repo import Importers

        account = Importers(self._family)._account(account_id)
        return account.institution, account.type.value

    def _editable(self, row: _FormatRow) -> bool:
        return self._family.is_admin or row.created_by == self._family.profile_id

    def _rows(self, db: Session) -> Sequence[_FormatRow]:
        from sqlalchemy import select

        from .._table import _FormatRow

        query = select(_FormatRow).where(_FormatRow.deleted_at.is_(None))
        return db.scalars(query.order_by(_FormatRow.name)).all()

    def _format(self, row: _FormatRow) -> StatementFormat:
        import json

        from .._model import ColumnMapping, StatementFormat

        return StatementFormat(
            id=row.id,
            name=row.name,
            institution=row.institution,
            account_type=row.account_type,
            columns=tuple(json.loads(row.columns)),
            mapping=ColumnMapping(**json.loads(row.mapping)),
            editable=self._editable(row),
            file_type=row.file_type,
        )
