"""The fields a rule is created and updated with."""

from __future__ import annotations

from typing import TYPE_CHECKING, TypedDict

if TYPE_CHECKING:
    from decimal import Decimal


class _RuleFields(TypedDict, total=False):
    merchant: str | None
    text: str | None
    min_amount: Decimal | str | int | None
    max_amount: Decimal | str | int | None
    account_id: str | None
    conditions: object
    actions: object
    enabled: bool
