"""Linking a refund or reimbursement to the payment it returns. Pro."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from .._base import _TransactionStore

if TYPE_CHECKING:
    from datetime import date

    from .._model import Transaction

__all__: list[str] = []

_MOST = 50
_MOST_LINKED = 1000


class _TransactionRefunds(_TransactionStore):
    """Mixin for refund links."""

    if TYPE_CHECKING:

        def get(self, transaction_id: str) -> Transaction: ...

    def can_link_refunds(self) -> bool:
        """Say whether the plan links refunds to payments."""
        return self._family._families._refund_links()

    def refund_candidates(
        self, transaction_id: str, *, search: str | None = None
    ) -> tuple[Transaction, ...]:
        """Return up to 50 payments that money received could be a refund of, newest first.

        Each is in your own accounts, in the same currency, dated no later, and has at least
        that much not yet refunded. None without Pro.
        """
        money = self.get(transaction_id)
        if money.transfer_id:
            return ()
        return self._payments(money.currency, money.amount_minor, money.date, search)

    def refund_candidates_for(
        self,
        account_id: str,
        amount_minor: int,
        on: date,
        *,
        search: str | None = None,
        currency: str | None = None,
    ) -> tuple[Transaction, ...]:
        """Return the same payments for money received that is not added yet.

        Raises:
            AccountNotFoundError: If the profile has no such account.
        """
        held = self._family.accounts.get(account_id)
        currency = currency if currency in held.currencies else held.currency
        return self._payments(currency, amount_minor, on, search)

    def _payments(
        self, currency: str, amount_minor: int, on: date, search: str | None
    ) -> tuple[Transaction, ...]:
        from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow

        from .._model import TransactionFilter
        from .._query._filters import _conditions
        from .._query._read import _accounts, _rows
        from ._refunds import _refunded_of

        if not self.can_link_refunds() or amount_minor <= 0:
            return ()
        accounts = _accounts(self._family, False)
        wanted = TransactionFilter(search=search, date_to=on)
        conditions = [
            *_conditions(wanted, [currency], self._family, everyone=False),
            _TxnRow.currency == currency,
            _TxnRow.transfer_id.is_(None),
            _TxnRow.fee_of_id.is_(None),
            -_TxnRow.amount_minor - _refunded_of(_TxnRow.id) >= amount_minor,
        ]
        with self._family._sessions()() as session:
            return _rows(
                session,
                accounts,
                conditions,
                owner=self._family.profile_id,
                limit=_MOST,
            )

    def refunds_of(self, payment_id: str) -> tuple[Transaction, ...]:
        """Return the refunds linked to a payment, newest first. Works on any plan.

        Raises:
            TransactionNotFoundError: If the profile has no such transaction.
        """
        from sqlalchemy import select

        from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow
        from penzo._db._vault_migrations._tables._link_tables import _RefundRow

        from .._query._read import _accounts, _rows

        payment = self.get(payment_id)
        linked = select(_RefundRow.refund_id).where(_RefundRow.payment_id == payment.id)
        accounts = _accounts(self._family, False)
        with self._family._sessions()() as session:
            return _rows(
                session,
                accounts,
                [_TxnRow.id.in_(linked)],
                owner=self._family.profile_id,
                limit=_MOST_LINKED,
            )

    def link_refund(self, transaction_id: str, payment_id: str) -> Transaction:
        """Link money received to the payment it returns. It takes the payment's category. Pro.

        Raises:
            TransactionLimitError: If the plan does not include it.
            TransactionError: If the two cannot be linked.
            TransactionNotFoundError: If the profile has no such transaction.
            ReadOnlyAccountError: If the refund's account is read-only.
        """
        from penzo._db._vault_migrations._tables._link_tables import _RefundRow

        from .._errors import TransactionError, TransactionLimitError
        from ._refunds import _check_refunds

        if not self.can_link_refunds():
            raise TransactionLimitError("Linking refunds needs Pro.")
        self._check_writable(self.get(transaction_id).account_id)
        with self._family.accounts._write() as session:
            row, line = self._found(session, transaction_id)
            paid, paid_line = self._found(session, payment_id)
            if row.amount_minor <= 0 or paid.amount_minor >= 0:
                raise TransactionError("Link money received to a payment.")
            if row.currency != paid.currency:
                raise TransactionError("A refund must be in the payment's currency.")
            if row.transfer_id or paid.transfer_id or paid.fee_of_id:
                raise TransactionError("A transfer cannot be refunded.")
            if session.get(_RefundRow, row.id) is not None:
                raise TransactionError("This refund is already linked.")
            session.add(
                _RefundRow(refund_id=row.id, payment_id=paid.id, category_id=line.category_id)
            )
            line.category_id = paid_line.category_id
            _check_refunds(session, row, line)
        return self.get(transaction_id)

    def unlink_refund(self, transaction_id: str) -> Transaction:
        """Unlink a refund, giving it its own category back. Works on any plan."""
        from penzo._db._vault_migrations._tables._link_tables import _RefundRow

        from .._errors import TransactionError
        from ._refunds import _unlink_refund

        self._check_writable(self.get(transaction_id).account_id)
        with self._family.accounts._write() as session:
            row: Any = self._found(session, transaction_id)[0]
            link = session.get(_RefundRow, row.id)
            if link is None:
                raise TransactionError("This transaction is not linked to a payment.")
            _unlink_refund(session, link)
        return self.get(transaction_id)
