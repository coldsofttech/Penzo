from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date
    from typing import Literal

__all__ = [
    "BalanceCheck",
    "ColumnMapping",
    "ImportRow",
    "ImportSummary",
    "StagedImport",
    "StatementFormat",
]


@dataclass(frozen=True)
class ColumnMapping:
    """Which column of a file holds what. Columns are named by their headings.

    Give either ``amount``, or ``debit`` and ``credit``.

    Attributes:
        date_format: A ``strptime`` format. Worked out from the file when None.
        decimal: The decimal separator, ``"."`` or ``","``. Worked out when None.
        invert: Flip the sign of ``amount``, for files that show spending as positive.
        transaction_id: The column with the bank's own ID for each transaction, if any.
        flag: A column saying whether ``amount`` is money in or out, such as ``Dr``/``Cr``.
        credit_values: What ``flag`` holds for money in. Anything else is money out.
        fill_dates: A row with no date has the date of the row above.
    """

    date: str
    description: str
    amount: str | None = None
    debit: str | None = None
    credit: str | None = None
    balance: str | None = None
    date_format: str | None = None
    decimal: str | None = None
    invert: bool = False
    transaction_id: str | None = None
    flag: str | None = None
    credit_values: tuple[str, ...] = ()
    fill_dates: bool = False

    def __post_init__(self) -> None:
        # Saved formats and the API give a list.
        object.__setattr__(self, "credit_values", tuple(self.credit_values))


@dataclass(frozen=True)
class ImportRow:
    """A row waiting for review. Change it with ``dataclasses.replace`` before saving.

    Money out is negative and money in is positive, in the account's minor units.

    Attributes:
        line: The line in the file, or None for a row added by hand.
        problem: Why the row could not be read, or None.
        duplicate: True when the account already has this transaction.
        include: Whether the row is saved.
        external_id: The bank's own ID for the transaction, or None.
        blocked: True when the account has it under the same bank ID, date and amount. Such a
            row cannot be saved again.
    """

    date: date | None
    description: str
    amount_minor: int | None
    balance_minor: int | None = None
    line: int | None = None
    problem: str | None = None
    duplicate: bool = False
    include: bool = True
    external_id: str | None = None
    blocked: bool = False


@dataclass(frozen=True)
class StagedImport:
    """A statement that has been read but not saved.

    Attributes:
        sample: The first rows of the file as text, in the order of ``columns``.
        file_type: ``"csv"`` or ``"pdf"``.
        layout: Where ``mapping`` came from: ``"saved"`` format, bank ``"profile"``,
            ``"detected"`` from the headings, or ``"chosen"`` by the caller.
        format_id: The saved format used, when ``layout`` is ``"saved"``.
        content: The file's bytes, kept encrypted when the statement is saved.
    """

    account_id: str
    file_name: str
    file_sha256: str
    currency: str
    columns: tuple[str, ...]
    mapping: ColumnMapping
    rows: tuple[ImportRow, ...]
    sample: tuple[tuple[str, ...], ...] = ()
    file_type: str = "csv"
    layout: str = "chosen"
    format_id: str | None = None
    content: bytes | None = field(default=None, repr=False)


@dataclass(frozen=True)
class BalanceCheck:
    """Whether a statement's running balance agrees with its amounts.

    Attributes:
        status: ``"passed"``, ``"failed"``, ``"incomplete"`` when an amount could not be read
            between two balances, ``"not_checked"`` when the file has too few balances, or
            ``"locked"`` when the plan does not include the warning.
        line: The first line that does not add up, when failed.
        difference_minor: How far that line's balance is from the expected one.
    """

    status: Literal["passed", "failed", "incomplete", "not_checked", "locked"]
    line: int | None = None
    difference_minor: int | None = None


@dataclass(frozen=True)
class ImportSummary:
    """What happened to a statement.

    Attributes:
        rows_read: How many rows were reviewed.
        needing_attention: Rows that could not be read as they were.
        duplicates: Rows the account already had.
        saved: Transactions added.
        balance_check: The running balance over every row read.
        transaction_id: One of those added, to undo the import with.
    """

    rows_read: int
    needing_attention: int
    duplicates: int
    saved: int
    balance_check: BalanceCheck
    transaction_id: str | None = None


@dataclass(frozen=True)
class StatementFormat:
    """A saved column mapping for statement files.

    Attributes:
        institution: The bank it is for, or None for any.
        account_type: The account type it is for, such as ``"current"``, or None for any.
        columns: The headings of the file it was set up with.
        file_type: The kind of file it reads, such as ``"csv"``.
        editable: Whether the signed-in profile can change or delete it.
    """

    id: str
    name: str
    institution: str | None
    account_type: str | None
    columns: tuple[str, ...]
    mapping: ColumnMapping
    editable: bool
    file_type: str
