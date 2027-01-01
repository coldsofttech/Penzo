"""The currencies an account holds besides its main one."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from .._store import _AccountStore

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

    from .._model import Account

__all__: list[str] = []

_MOST = 20


class _AccountCurrencies(_AccountStore):
    """Mixin for an account that holds several currencies."""

    def set_currencies(self, account_id: str, others: Iterable[Mapping[str, Any]]) -> Account:
        """Choose the currencies the account holds besides its main one. Adding one needs Pro.

        Args:
            others: One ``{"currency": code}`` for each, optionally with
                ``opening_balance_minor`` and ``opening_date`` together.

        Raises:
            AccountError: If one is not allowed, or one being removed has transactions.
            AccountLimitError: If a currency is added without Pro.
            ReadOnlyAccountError: If the account is read-only.
        """
        from sqlalchemy import select

        from penzo._db._vault_migrations._tables._currency_tables import _AccountCurrencyRow
        from penzo.data._helpers import utc_now

        from .._errors import AccountError, AccountLimitError, ReadOnlyAccountError
        from .._validation._rules import _check_currency
        from ._balance import _check_opening

        if self._to_accounts([self._found_row(account_id)])[0].read_only:
            raise ReadOnlyAccountError("This account is read-only on the current plan.")
        wanted: dict[str, tuple[Any, Any]] = {}
        for each in others:
            code = _check_currency(each.get("currency"))
            if code in wanted:
                raise AccountError("Each currency can be added once.")
            wanted[code] = _check_opening(
                each.get("opening_balance_minor"), each.get("opening_date")
            )
        if len(wanted) > _MOST:
            raise AccountError(f"An account holds at most {_MOST} other currencies.")
        allowed = self._family._families._multi_currency()
        with self._write() as session:
            row = self._row(session, account_id)
            if row.currency in wanted:
                raise AccountError(f"{row.currency} is already the account's currency.")
            query = select(_AccountCurrencyRow).where(_AccountCurrencyRow.account_id == row.id)
            held = {each.currency: each for each in session.scalars(query)}
            if wanted.keys() - held.keys() and not allowed:
                raise AccountLimitError("Several currencies in one account need Pro.")
            for code in held.keys() - wanted.keys():
                if _used(session, row.id, code):
                    raise AccountError(f"The account has transactions in {code}.")
                session.delete(held[code])
            for code, (opening, day) in wanted.items():
                entry = held.get(code)
                if entry is None:
                    entry = _AccountCurrencyRow(
                        account_id=row.id, currency=code, created_at=utc_now()
                    )
                    session.add(entry)
                entry.opening_minor, entry.opening_date = opening, day
        return self._to_accounts([row])[0]

    def _found_row(self, account_id: str) -> Any:
        with self._family._sessions()() as session:
            return self._row(session, account_id)


def _used(session: Any, account_id: str, currency: str) -> bool:
    from sqlalchemy import select

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow

    query = select(_TxnRow.id).where(
        _TxnRow.account_id == account_id,
        _TxnRow.currency == currency,
        _TxnRow.deleted_at.is_(None),
    )
    return session.scalar(query.limit(1)) is not None


def _is_held(session: Any, account_id: str, currency: str) -> bool:
    """Say whether an account holds a currency besides its main one."""
    from penzo._db._vault_migrations._tables._currency_tables import _AccountCurrencyRow

    return session.get(_AccountCurrencyRow, (account_id, currency)) is not None
