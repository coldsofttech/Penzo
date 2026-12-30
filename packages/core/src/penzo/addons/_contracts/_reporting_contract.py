"""What an add-on may add to the figures Penzo reports."""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from datetime import date

    from penzo.accounts import BalanceTrend
    from penzo.families import FamilySession

__all__: list[str] = []


class _ReportingAddon(Protocol):
    def money_breakdowns(self) -> bool:
        """Say whether money can be broken down by month, category and merchant. Optional."""
        ...

    def balance_trends(
        self, family: FamilySession, date_from: date | None, date_to: date | None, everyone: bool
    ) -> tuple[BalanceTrend, ...]:
        """Optional. Return how each open account's balance moved over a period.

        Asked only when ``money_breakdowns`` says they are unlocked.
        """
        ...
