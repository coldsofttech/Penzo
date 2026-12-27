"""Reading a statement, and saving it once reviewed."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from penzo.accounts import Account
    from penzo.family._session import FamilySession

    from ._formats import StatementFormats
    from ._model import ColumnMapping, ImportSummary, StagedImport

__all__ = ["Importers"]


class Importers:
    """Statement import for the signed-in profile's accounts. Get it from
    ``FamilySession.importers``. Nothing is saved until ``commit``.
    """

    def __init__(self, family: FamilySession) -> None:
        self._family = family

    @property
    def formats(self) -> StatementFormats:
        """The family's saved statement formats."""
        from ._formats import StatementFormats

        return StatementFormats(self._family)

    def read(
        self,
        account_id: str,
        source: bytes | str | Path,
        *,
        file_name: str | None = None,
        mapping: ColumnMapping | None = None,
    ) -> StagedImport:
        """Read a CSV statement for review.

        Args:
            account_id: The account it belongs to.
            source: The file's contents, or its path.
            file_name: The name to record. Required when ``source`` is the contents.
            mapping: Which columns hold what. Worked out from the headings when None.

        Raises:
            MappingRequiredError: If the columns cannot be worked out.
            StatementError: If the file cannot be read.
            AccountNotFoundError: If the profile has no such account.
            ReadOnlyAccountError: If the account is read-only.
        """
        import hashlib
        from dataclasses import replace
        from pathlib import Path

        from penzo.countries import Country

        from .._config import _IMPORTERS_FILE, _load_table
        from ._csv import _read, _settings
        from ._detect import _detect
        from ._duplicates import _mark
        from ._errors import MappingRequiredError, StatementError
        from ._model import StagedImport
        from ._normalise import _check_mapping, _complete, _inverted, _rows
        from ._profiles._match import _profile_mapping

        account = self._account(account_id)
        if isinstance(source, bytes):
            data = source
        else:
            path = Path(source)
            file_name = file_name or path.name
            try:
                with path.open("rb") as file:
                    data = file.read(_settings()["max_bytes"] + 1)
            except OSError:
                raise StatementError("The file could not be opened.") from None
        # Keep only the name: a folder in it says nothing and may be private.
        file_name = (file_name or "").replace("\\", "/").rsplit("/", 1)[-1].strip()[:255]
        if not file_name:
            raise StatementError("A file name is required.")
        table = _read(data)
        sample_rows = _load_table(_IMPORTERS_FILE, "rows")["sample_rows"]
        chosen = (
            mapping
            or _profile_mapping(
                table.columns,
                country=str(account.country),
                account_type=account.type.value,
                bank=account.institution,
            )
            or _detect(table.columns)
        )
        if chosen is None:
            raise MappingRequiredError(
                "Choose which columns hold the date, description and amount.",
                table.columns,
                [cells for _, cells in table.rows[:sample_rows]],
            )
        _check_mapping(chosen, table.columns)
        month_first = account.country == Country.US
        complete = _complete(chosen, table, month_first=month_first)
        is_card = account.type.value == "credit"
        if mapping is None and is_card and complete.amount and not complete.flag:
            complete = replace(complete, invert=_inverted(complete, table, account.currency))
        rows = _rows(table, complete, account.currency)
        with self._family._sessions()() as session:
            rows = _mark(session, account.id, rows)
        return StagedImport(
            account_id=account.id,
            file_name=file_name,
            file_sha256=hashlib.sha256(data).hexdigest(),
            currency=account.currency,
            columns=tuple(table.columns),
            mapping=complete,
            rows=tuple(rows),
            sample=tuple(tuple(cells) for _, cells in table.rows[:sample_rows]),
        )

    def suggest_account(self, data: bytes) -> str | None:
        """Return the id of the account whose number appears in the file, or None if none or
        several do.

        Raises:
            StatementError: If the file cannot be read.
        """
        from ._csv import _decode
        from ._suggest import _suggest

        return _suggest(self._family.accounts.list(), _decode(data))

    def commit(
        self,
        staged: StagedImport,
        *,
        progress: Callable[[int, int], None] | None = None,
        cancelled: Callable[[], bool] | None = None,
    ) -> ImportSummary:
        """Save the rows marked ``include``, all of them or none.

        Args:
            staged: What ``read`` returned, with any edits to its rows.
            progress: Called with the rows saved so far and the total.
            cancelled: Called before each row; return True to stop and save nothing.

        Raises:
            ImportCancelledError: If cancelled.
            StatementError: If a row to be saved is incomplete, or there are none.
            AccountNotFoundError: If the profile has no such account.
            ReadOnlyAccountError: If the account is read-only.
        """
        from ._commit import _checked, _save
        from ._duplicates import _refuse_repeats
        from ._model import ImportSummary

        account = self._account(staged.account_id)
        rows = _checked(staged.rows)
        accounts = self._family.accounts
        with accounts._write() as session:
            accounts._row(session, account.id)
            _refuse_repeats(session, account.id, rows)
            _save(session, staged, rows, account.currency, progress, cancelled)
        return ImportSummary(
            rows_read=len(staged.rows),
            needing_attention=sum(row.problem is not None for row in staged.rows),
            duplicates=sum(row.duplicate for row in staged.rows),
            saved=len(rows),
        )

    def _account(self, account_id: str) -> Account:
        """Return an account that can be imported into. A closed one can, for its history."""
        from penzo.accounts import ReadOnlyAccountError

        account = self._family.accounts.get(account_id)
        if account.read_only:
            raise ReadOnlyAccountError("This account is read-only on the current plan.")
        return account
