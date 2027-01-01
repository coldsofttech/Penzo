"""What an add-on may add to the way transactions are linked."""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from datetime import date

    from penzo.families import FamilySession
    from penzo.transactions import Transaction, TransferSuggestion

__all__: list[str] = []


class _LinkingAddon(Protocol):
    def transfer_suggestions(self) -> bool:
        """Optional. Say whether transfers are suggested, and card payments left out."""
        ...

    def suggested_transfers(
        self, family: FamilySession, days: int
    ) -> tuple[TransferSuggestion, ...]:
        """Optional. Return pairs that look like transfers, at most ``days`` apart.

        This and the two below are asked only when ``transfer_suggestions`` says so.
        """
        ...

    def confirm_transfer(self, family: FamilySession, out_id: str, in_id: str, days: int) -> None:
        """Optional. Link a suggested pair as one transfer."""
        ...

    def dismiss_transfer(self, family: FamilySession, out_id: str, in_id: str, days: int) -> None:
        """Optional. Never suggest this pair again."""
        ...

    def refund_links(self) -> bool:
        """Optional. Say whether a refund can be linked to the payment it returns."""
        ...

    def refund_candidates(
        self,
        family: FamilySession,
        currency: str,
        amount_minor: int,
        on: date,
        search: str | None,
    ) -> tuple[Transaction, ...]:
        """Optional. Return the payments that money received could be a refund of.

        This and ``link_refund`` are asked only when ``refund_links`` says so.
        """
        ...

    def link_refund(self, family: FamilySession, transaction_id: str, payment_id: str) -> None:
        """Optional. Link money received to the payment it returns."""
        ...
