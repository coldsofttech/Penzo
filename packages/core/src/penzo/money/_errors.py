from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable


class MoneyError(ValueError):
    """Raised when an amount, currency code or money operation is invalid."""

    def __init__(self, message: str, codes: Iterable[str] | None = None) -> None:
        super().__init__(message)
        self.codes = list(codes) if codes else []


__all__ = ["MoneyError"]
