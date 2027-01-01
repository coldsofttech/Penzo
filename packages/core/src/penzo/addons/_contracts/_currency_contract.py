"""What an add-on may unlock about currencies."""

from __future__ import annotations

from typing import Protocol

__all__: list[str] = []


class _CurrencyAddon(Protocol):
    def multi_currency_accounts(self) -> bool:
        """Say whether an account can hold several currencies.

        Optional: an add-on without it leaves one currency to an account.
        """
        ...
