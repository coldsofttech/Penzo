"""What an add-on may add to the way transactions are linked."""

from __future__ import annotations

from typing import Protocol

__all__: list[str] = []


class _LinkingAddon(Protocol):
    def transfer_suggestions(self) -> bool:
        """Optional. Say whether transfers are suggested, and card payments left out."""
        ...

    def refund_links(self) -> bool:
        """Optional. Say whether a refund can be linked to the payment it returns."""
        ...
