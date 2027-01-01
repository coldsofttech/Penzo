"""Reading saved formats, and finding the one for a file."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence

    from penzo._db._vault_migrations._tables._format_tables import _FormatRow
    from penzo.families import FamilySession

    from .._model import ColumnMapping, StatementFormat

__all__: list[str] = []


def _to_format(row: _FormatRow, editable: bool) -> StatementFormat:
    import json

    from .._model import ColumnMapping, StatementFormat

    return StatementFormat(
        id=row.id,
        name=row.name,
        institution=row.institution,
        account_type=row.account_type,
        columns=tuple(json.loads(row.columns)),
        mapping=ColumnMapping(**json.loads(row.mapping)),
        editable=editable,
        file_type=row.file_type,
    )


def _saved_layout(
    family: FamilySession,
    columns: Sequence[str],
    *,
    bank: str | None,
    account_type: str,
    file_type: str,
) -> tuple[str, ColumnMapping] | None:
    """Return the ID and mapping of the saved format for a file, or None.

    A format for the account's bank wins over one for any bank, then the latest saved.
    """
    import json

    from sqlalchemy import select

    from penzo._db._vault_migrations._tables._format_tables import _FormatRow

    from .._shared._columns import _renamed, _same_headings

    query = select(_FormatRow).where(
        _FormatRow.deleted_at.is_(None), _FormatRow.file_type == file_type
    )
    key = (bank or "").casefold()
    with family._sessions()() as db:
        matches = [
            row
            for row in db.scalars(query)
            if row.account_type in (None, account_type)
            and (row.institution is None or row.institution.casefold() == key)
            and _same_headings(json.loads(row.columns), columns)
        ]
        if not matches:
            return None
        best = max(
            matches,
            key=lambda row: (row.institution is not None, row.updated_at or row.created_at),
        )
        found = _to_format(best, editable=False)
    return found.id, _renamed(found.mapping, columns)
