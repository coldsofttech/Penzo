"""Changing, closing and deleting an account."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .._balances._currencies import _AccountCurrencies

if TYPE_CHECKING:
    from datetime import date
    from types import EllipsisType

    from sqlalchemy.orm import Session

    from penzo._db._vault_migrations._tables._ledger_tables import _AccountRow
    from penzo.countries import Country

    from .._account_type_enum import AccountType
    from .._model import Account, AccountContents

__all__: list[str] = []


class _AccountEditing(_AccountCurrencies):
    """Mixin for changes. A read-only account cannot be edited, but can be closed or deleted."""

    def update(
        self,
        account_id: str,
        *,
        name: str | EllipsisType = ...,
        institution: str | EllipsisType | None = ...,
        account_type: AccountType | str | EllipsisType = ...,
        currency: str | EllipsisType = ...,
        country: Country | str | EllipsisType = ...,
        account_number: str | EllipsisType | None = ...,
        sort_code: str | EllipsisType | None = ...,
        ifsc: str | EllipsisType | None = ...,
        routing_number: str | EllipsisType | None = ...,
        card_ending: str | EllipsisType | None = ...,
        email: str | EllipsisType | None = ...,
        opening_balance_minor: int | EllipsisType | None = ...,
        opening_date: date | EllipsisType | None = ...,
    ) -> Account:
        """Change several details at once. Details left out stay as they are.

        An identifier passed as None is cleared. Current, savings, credit and wallet accounts
        cannot be left without an institution.

        Raises:
            AccountError: If a detail is not allowed, or the currency of an account with
                transactions would change.
            AccountNotFoundError: If the profile has no such account.
            AccountLimitError: If the new type has no free slot.
            ReadOnlyAccountError: If the account is read-only.
        """
        from penzo.institutions._custom._plan import _check_unlocked, _locked_names

        from .._balances._balance import _set_opening
        from .._balances._currencies import _is_held
        from .._errors import AccountError, ReadOnlyAccountError
        from .._validation._identifiers import _check_allowed, _clean_identifier, _identifiers
        from .._validation._rules import (
            _check_country,
            _check_currency,
            _check_type,
            _clean_institution,
            _clean_text,
            _group_of,
            _require_institution,
        )

        if self._to_accounts([self._found(account_id)])[0].read_only:
            raise ReadOnlyAccountError("This account is read-only on the current plan.")
        given = {
            "account_number": account_number,
            "sort_code": sort_code,
            "ifsc": ifsc,
            "routing_number": routing_number,
            "card_ending": card_ending,
            "email": email,
        }
        changes = {f: _clean_identifier(f, v) for f, v in given.items() if v is not ...}
        kind = None if account_type is ... else _check_type(account_type)
        limit = None if kind is None else self._limit(_group_of(kind))
        locked = frozenset() if institution is ... else _locked_names(self._family)
        with self._write() as session:
            row = self._row(session, account_id)
            if name is not ...:
                row.name = _clean_text(name, "Name")
            if institution is not ...:
                chosen = _clean_institution(institution)
                # An account keeps the institution it already has, whatever the plan.
                if (chosen or "").casefold() != (row.institution or "").casefold():
                    _check_unlocked(chosen, locked)
                row.institution = chosen
            if currency is not ...:
                code = _check_currency(currency)
                if code != row.currency and self._contents(session, row).transactions:
                    raise AccountError("An account with transactions keeps its currency.")
                if _is_held(session, row.id, code):
                    raise AccountError(f"The account already holds {code} as another currency.")
                row.currency = code
            if kind is not None and kind != row.type:
                moved = _group_of(kind) != _group_of(row.type)
                row.type = kind
                if moved and row.closed_at is None:
                    self._claim_slot(session, _group_of(kind), limit)
            if country is not ...:
                row.country = _check_country(country)
            if institution is not ... or kind is not None:
                _require_institution(row.type, row.institution)
            for field, value in changes.items():
                setattr(row, field, value)
            _set_opening(row, opening_balance_minor, opening_date)
            if changes or kind is not None or country is not ...:
                _check_allowed(row.type, row.country, {f: getattr(row, f) for f in _identifiers()})
        return self._to_accounts([row])[0]

    def close(self, account_id: str) -> Account:
        """Close an account. Its history is kept and it stops counting against the plan."""
        from penzo.data._helpers import utc_now

        with self._write() as session:
            row = self._row(session, account_id)
            row.closed_at = row.closed_at or utc_now()
        return self._to_accounts([row])[0]

    def reopen(self, account_id: str) -> Account:
        """Open a closed account again.

        Raises:
            AccountLimitError: If there is no free slot for its type.
        """
        from .._validation._rules import _group_of

        group = _group_of(self._found(account_id).type)
        limit = self._limit(group)
        with self._write() as session:
            row = self._row(session, account_id)
            if row.closed_at is not None:
                row.closed_at = None
                self._claim_slot(session, group, limit)
        return self._to_accounts([row])[0]

    def contents(self, account_id: str) -> AccountContents:
        """Return what deleting an account would remove, to show before confirming."""
        with self._family._sessions()() as session:
            return self._contents(session, self._row(session, account_id))

    def delete(self, account_id: str) -> None:
        """Delete an account with its statements, their files and its transactions.

        The statement files cannot be recovered, so ask for confirmation first.
        """
        from penzo.statements._keep import _discard_unused

        from ._removal import _delete

        with self._write() as session:
            _delete(session, [self._row(session, account_id).id])
        _discard_unused(self._family)

    def _found(self, account_id: str) -> _AccountRow:
        with self._family._sessions()() as session:
            return self._row(session, account_id)

    def _contents(self, session: Session, row: _AccountRow) -> AccountContents:
        from sqlalchemy import func, select

        from penzo._db._vault_migrations._tables._ledger_tables import _StatementRow, _TxnRow

        from .._model import AccountContents

        counts = [
            session.scalar(
                select(func.count(table.id)).where(
                    table.account_id == row.id, table.deleted_at.is_(None)
                )
            )
            for table in (_StatementRow, _TxnRow)
        ]
        return AccountContents(statements=counts[0] or 0, transactions=counts[1] or 0)
