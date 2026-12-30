"""What categorising returns."""

from __future__ import annotations

from dataclasses import dataclass

__all__: list[str] = []


@dataclass(frozen=True)
class Categorisation:
    """The category chosen for a description, and why."""

    merchant: str
    category_id: str
    reason: str
    merchant_type: str | None = None
    transfer_account_id: str | None = None
    review: bool = False
    rule_id: str | None = None
