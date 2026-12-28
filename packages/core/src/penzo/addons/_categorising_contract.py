"""What an add-on may add to the way transactions are categorised."""

from __future__ import annotations

from typing import Any, Protocol

__all__: list[str] = []


class _CategorisingAddon(Protocol):
    def category_rules(self) -> list[dict[str, Any]]:
        """Optional. Return the licensed categorisation rules, tried before Penzo's own.

        Each has ``direction`` (in, out or any), ``category`` (a key), ``words``; optionally
        ``first``, ``merchant``, ``country``, ``account_type``, ``min_amount``, ``max_amount``.
        """
        ...

    def learns_categories(self) -> bool:
        """Optional. Say whether changed categories are remembered for later transactions."""
        ...

    def detects_recurring(self) -> bool:
        """Optional. Say whether monthly repeating payments are filed as subscriptions."""
        ...
