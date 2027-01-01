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

    def rule_matches(self, rule: dict[str, Any], facts: dict[str, Any]) -> bool | None:
        """Optional. Say whether a family rule's text and conditions match a transaction."""
        ...

    def learned_name(self, text: str) -> str | None:
        """Optional. Return the form a tidied name is learned under, empty to never learn it."""
        ...

    def learned_choice(self, found: dict[str, Any], name: str) -> dict[str, Any] | None:
        """Optional. Return the ``category_id`` and ``merchant`` to use from what was learned.

        ``found`` has ``category_id``, ``hits`` and ``merchant``. None leaves it unused.
        """
        ...

    def learned_entry(
        self, found: dict[str, Any] | None, category_id: str | None, merchant: str | None
    ) -> dict[str, Any] | None:
        """Optional. Return what to remember after a change, shaped like ``found``.

        An empty dict forgets the name. ``category_id`` is None for uncategorised.
        """
        ...

    def recurring_payments(
        self, payments: list[dict[str, Any]], added: list[str]
    ) -> dict[str, str] | None:
        """Optional. Return a category key for each added payment that recurs, by its ``id``.

        Each payment has ``id``, ``merchant``, ``described``, ``amount`` and ``date``.
        """
        ...

    def refund_category(
        self, refund: dict[str, Any], purchases: list[dict[str, Any]]
    ) -> str | None:
        """Optional. Return the category money back from a merchant belongs to."""
        ...

    def moved_learned(
        self, entries: list[dict[str, Any]], into: str | None
    ) -> list[dict[str, Any]] | None:
        """Optional. Return learned choices as they are after their category is removed.

        Each has ``id`` and ``category_id``. One left out is forgotten.
        """
        ...

    def detects_recurring(self) -> bool:
        """Optional. Say whether monthly repeating payments are filed as subscriptions."""
        ...
