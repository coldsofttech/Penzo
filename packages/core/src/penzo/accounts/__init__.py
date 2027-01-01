"""The accounts of the signed-in profile."""

from __future__ import annotations

from ._account_type_enum import AccountType
from ._balances._trend import BalancePoint, BalanceTrend
from ._errors import (
    AccountError,
    AccountLimitError,
    AccountNotFoundError,
    ReadOnlyAccountError,
)
from ._model import Account, AccountContents, CurrencyBalance, TransferTarget
from ._repo import Accounts
from ._validation._details import (
    AccountDetails,
    CashAccount,
    CreditAccount,
    CurrentAccount,
    OtherAccount,
    SavingsAccount,
    WalletAccount,
)
from ._validation._identifier_rules import identifier_rules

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
    "CurrencyBalance",
    "CurrentAccount",
    "OtherAccount",
    "ReadOnlyAccountError",
    "SavingsAccount",
    "TransferTarget",
    "WalletAccount",
    "identifier_rules",
]
