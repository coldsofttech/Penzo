"""Suggested transfers. Pro: the transfers add-on finds and links them."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from .._base import _TransactionStore

if TYPE_CHECKING:
    from collections.abc import Callable

    from ._link_model import TransferSuggestion

__all__: list[str] = []

_DEFAULT_DAYS = 3
_MOST_DAYS = 14
# The meta table's key holds 40 characters, so the prefix is short.
_DAYS_KEY = "td:"


class _TransactionMatching(_TransactionStore):
    """Mixin for suggested transfers."""

    def can_suggest_transfers(self) -> bool:
        """Say whether the plan suggests transfers."""
        return self._family._families._transfer_suggestions()

    def transfer_days(self) -> int:
        """Return how many days apart the two sides of a suggestion can be."""
        from penzo._db._vault_migrations._tables._vault_tables import _MetaRow

        with self._family._sessions()() as session:
            row = session.get(_MetaRow, _DAYS_KEY + self._family.profile_id)
            return _DEFAULT_DAYS if row is None else int(row.value)

    def set_transfer_days(self, days: int) -> None:
        """Set how many days apart the two sides can be, from 0 to 14. Pro."""
        from penzo._db._vault_migrations._tables._vault_tables import _MetaRow

        from .._errors import TransactionError

        self._require_suggestions()
        if not 0 <= days <= _MOST_DAYS:
            raise TransactionError(f"Choose from 0 to {_MOST_DAYS} days.")
        key = _DAYS_KEY + self._family.profile_id
        with self._family.accounts._write() as session:
            session.merge(_MetaRow(key=key, value=str(days)))

    def transfer_suggestions(self) -> tuple[TransferSuggestion, ...]:
        """Return pairs that look like transfers, newest first. None without Pro."""
        ask = self._suggester("suggested_transfers")
        return () if ask is None else tuple(ask(self._family, self.transfer_days()))

    def confirm_transfer(self, out_id: str, in_id: str) -> None:
        """Link a suggested pair as one transfer. Both entries are kept as they are. Pro.

        Raises:
            TransactionLimitError: If the plan does not include it.
            TransactionNotFoundError: If the pair is not a current suggestion.
        """
        ask = self._require_suggester("confirm_transfer")
        ask(self._family, out_id, in_id, self.transfer_days())

    def dismiss_transfer(self, out_id: str, in_id: str) -> None:
        """Never suggest this pair again. Pro."""
        ask = self._require_suggester("dismiss_transfer")
        ask(self._family, out_id, in_id, self.transfer_days())

    def _suggester(self, method: str) -> Callable[..., Any] | None:
        """Return the add-on's method, or None when the plan does not suggest transfers."""
        from penzo.addons._asked import _hook

        return _hook(self._family, method) if self.can_suggest_transfers() else None

    def _require_suggester(self, method: str) -> Callable[..., Any]:
        ask = self._suggester(method)
        if ask is None:
            raise self._needs_pro()
        return ask

    def _require_suggestions(self) -> None:
        if not self.can_suggest_transfers():
            raise self._needs_pro()

    def _needs_pro(self) -> Exception:
        from .._errors import TransactionLimitError

        return TransactionLimitError("Suggested transfers need Pro.")
