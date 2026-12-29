"""Reading a statement, and saving it once reviewed."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence
    from pathlib import Path

    from penzo.accounts import Account
    from penzo.families import FamilySession

    from ._format import StatementFormats
    from ._model import BalanceCheck, ColumnMapping, ImportRow, ImportSummary, StagedImport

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
        from ._format import StatementFormats

        return StatementFormats(self._family)

    def can_import_several(self) -> bool:
        """Say whether the plan lets several files be chosen at once."""
        return self._family._families._multi_file_import()

    def read(
        self,
        account_id: str,
        source: bytes | str | Path,
        *,
        file_name: str | None = None,
        mapping: ColumnMapping | None = None,
        password: str | None = None,
        remember_password: bool = False,
        section: str | None = None,
        year: int | None = None,
        currency: str | None = None,
        progress: Callable[[int, int], None] | None = None,
        cancelled: Callable[[], bool] | None = None,
    ) -> StagedImport:
        """Read a CSV or digital PDF statement for review.

        Args:
            account_id: The account it belongs to.
            source: The file's contents, or its path.
            file_name: The name to record. Required when ``source`` is the contents.
            mapping: Which columns hold what. Worked out from the headings when None.
            password: Opens a locked PDF. The account's remembered one is tried when None.
            remember_password: Keep ``password`` for the account once it has opened the file.
            section: Which account's part of a PDF covering several to read.
            year: The year a PDF ends in, used only when none of its dates say.
            currency: One of the account's currencies the statement is in; its main one if None.
            progress: Called with the PDF pages read so far and the total.
            cancelled: Called before each PDF page; return True to stop.

        Raises:
            MappingRequiredError: If the columns cannot be worked out.
            SectionRequiredError: If the PDF covers several accounts and ``section`` names none.
            YearRequiredError: If a PDF's dates have no year and ``year`` is None.
            PasswordRequiredError: If the PDF is locked and no password opens it.
            ImportCancelledError: If cancelled.
            StatementError: If the file cannot be read.
            AccountNotFoundError: If the profile has no such account.
            ReadOnlyAccountError: If the account is read-only.
        """
        from ._reading._read import _stage

        return _stage(
            self._family,
            self._account(account_id),
            source,
            file_name=file_name,
            mapping=mapping,
            password=password,
            remember_password=remember_password,
            section=section,
            year=year,
            currency=currency,
            progress=progress,
            cancelled=cancelled,
        )

    def has_password(self, account_id: str) -> bool:
        """Say whether a PDF password is remembered for the account.

        Raises:
            AccountNotFoundError: If the profile has no such account.
        """
        from ._reading._passwords import _remembered

        return _remembered(self._family, self._family.accounts.get(account_id).id) is not None

    def forget_password(self, account_id: str) -> None:
        """Forget the account's remembered PDF password, if it has one.

        Raises:
            AccountNotFoundError: If the profile has no such account.
        """
        from ._reading._passwords import _forget

        _forget(self._family, self._family.accounts.get(account_id).id)

    def suggest_account(self, data: bytes) -> str | None:
        """Return the id of the account whose number appears in the file, or None if none or
        several do.

        Raises:
            StatementError: If the file cannot be read.
        """
        from ._reading._suggest import _suggest_from_file

        return _suggest_from_file(self._family.accounts.list(), data)

    def check_balances(self, rows: Sequence[ImportRow], *, invert: bool = False) -> BalanceCheck:
        """Check the running balance of rows under review. Nothing is saved.

        Args:
            rows: The rows read, with any edits. Rows added by hand are ignored.
            invert: The mapping's ``invert``.

        Returns:
            The check, with status ``"locked"`` when the plan does not include the warning.
        """
        from ._model import BalanceCheck
        from ._rows._balances import _check_balances

        check = _check_balances(rows, invert)
        if self._family._families._balance_warnings():
            return check
        return BalanceCheck("locked")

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
        from penzo._engine._categorise import _Categoriser, _prepare
        from penzo._engine._recurring import _file_recurring
        from penzo.transactions._currency import _chosen_currency

        from ._commit import _checked, _save
        from ._model import ImportSummary
        from ._rows._duplicates import _refuse_repeats

        account = self._account(staged.account_id)
        currency = _chosen_currency(self._family, account, staged.currency or None)
        rows = _checked(staged.rows)
        accounts = self._family.accounts
        rules = self._family.category_rules
        _prepare(rules)
        with accounts._write() as session:
            accounts._row(session, account.id)
            _refuse_repeats(session, account.id, rows, currency)
            categorise = _Categoriser(rules, session)
            added = _save(session, staged, rows, currency, categorise, progress, cancelled)
            _file_recurring(self._family, session, account.id, added)
        return ImportSummary(
            rows_read=len(staged.rows),
            needing_attention=sum(row.problem is not None for row in staged.rows),
            duplicates=sum(row.duplicate for row in staged.rows),
            saved=len(rows),
            balance_check=self.check_balances(staged.rows, invert=staged.mapping.invert),
        )

    def _account(self, account_id: str) -> Account:
        """Return an account that can be imported into. A closed one can, for its history."""
        from penzo.accounts import ReadOnlyAccountError

        account = self._family.accounts.get(account_id)
        if account.read_only:
            raise ReadOnlyAccountError("This account is read-only on the current plan.")
        return account
