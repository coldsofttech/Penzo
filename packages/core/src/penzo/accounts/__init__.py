"""The accounts of the signed-in profile."""

from __future__ import annotations

from ._account_type_enum import AccountType
from ._details import (
    AccountDetails,
    CashAccount,
    CreditAccount,
    CurrentAccount,
    OtherAccount,
    SavingsAccount,
    WalletAccount,
)
from ._errors import (
    AccountError,
    AccountLimitError,
    AccountNotFoundError,
    ReadOnlyAccountError,
)
from ._identifier_rules import identifier_rules
from ._model import Account, AccountContents, TransferTarget
from ._repo import Accounts
from ._trend import BalancePoint, BalanceTrend

__all__ = [
    "Account",
    "AccountContents",
    "AccountDetails",
    "AccountError",
    "AccountLimitError",
    "AccountNotFoundError",
    "AccountType",
    "Accounts",
    "BalancePoint",
    "BalanceTrend",
    "CashAccount",
    "CreditAccount",
    "CurrentAccount",
    "OtherAccount",
    "ReadOnlyAccountError",
    "SavingsAccount",
    "TransferTarget",
    "WalletAccount",
    "identifier_rules",
]
