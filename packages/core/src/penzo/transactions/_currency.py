"""Which of an account's currencies a transaction is in."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from penzo.families import FamilySession

__all__: list[str] = []


def _chosen_currency(family: FamilySession, account: Any, currency: str | None) -> str:
    """Return the currency to use in an account: its main one unless another is named.

    Raises:
        TransactionError: If the account does not hold it.
        TransactionLimitError: If it is not the main one and the plan has one currency.
    """
    from ._errors import TransactionError, TransactionLimitError

    if currency is None or currency == account.currency:
        return str(account.currency)
    if currency not in getattr(account, "currencies", ()):
        raise TransactionError("The account does not hold that currency.")
    if not family._families._multi_currency():
        raise TransactionLimitError("Several currencies in one account need Pro.")
    return currency


def _held_currencies(accounts: Any) -> list[str]:
    """Return every currency the accounts hold, in order."""
    return sorted({currency for account in accounts for currency in account.currencies})


def _recurrency(family: FamilySession, account: Any, row: Any, line: Any, currency: str) -> None:
    """Move a transaction added by hand, with no links, to another of its currencies."""
    from ._errors import LockedValueError

    if row.statement_id is not None or row.transfer_id or row.fee_of_id:
        raise LockedValueError("The currency of an imported or linked transaction is locked.")
    row.currency = line.currency = _chosen_currency(family, account, currency)
