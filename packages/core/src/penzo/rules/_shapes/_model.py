"""What callers get back about rules."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from decimal import Decimal
    from typing import Any

__all__: list[str] = []


@dataclass(frozen=True)
class RuleInfo:
    """A rule that chooses a category. Every condition that is set must match."""

    id: str
    category_id: str
    merchant: str | None
    text: str | None
    min_amount: Decimal | None
    max_amount: Decimal | None
    account_id: str | None
    shared: bool
    conditions: dict[str, Any] = field(default_factory=dict)
    actions: dict[str, Any] = field(default_factory=dict)
    enabled: bool = True
