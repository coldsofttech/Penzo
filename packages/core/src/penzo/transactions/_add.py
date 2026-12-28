"""Adding transactions."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ._base import _TransactionStore

if TYPE_CHECKING:
    from datetime import date

    from ._model import Transaction

__all__: list[str] = []


class _TransactionAdd(_TransactionStore):
    """Mixin for adding."""

    if TYPE_CHECKING:

        def get(self, transaction_id: str) -> Transaction: ...

    def add(
        self,
        account_id: str,
        date: date,
        amount_minor: int,
        *,
        description: str | None = None,
        merchant: str | None = None,
        category_id: str | None = None,
        note: str | None = None,
        transfer_account_id: str | None = None,
        transfer_amount_minor: int | None = None,
    ) -> Transaction:
        """Add a transaction by hand, in the account's currency.

        A category and merchant left out are filled in from the description.

        Args:
            amount_minor: Money out is negative, money in is positive.
            transfer_account_id: Your other account, to record both sides of a transfer.
                The category is then Transfers, "Between my accounts" unless one is given.
            transfer_amount_minor: The size in the other account's currency, if it differs.

        Raises:
            TransactionError: If a detail is not allowed.
            AccountNotFoundError: If the profile has no such account.
            ReadOnlyAccountError: If the account is read-only.
        """
        from decimal import Decimal

        from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow, _TxnRow
        from penzo._engine._categorise import _Categoriser, _prepare
        from penzo._engine._recurring import _file_recurring
        from penzo.categories._plan import _sync_plan
        from penzo.data import new_id, utc_now
        from penzo.money._currency import _exponent

        from ._errors import TransactionError
        from ._transfers import _is_transfer, _link, _own_accounts_category
        from ._values import _amount, _day, _text

        day, amount = _day(date), _amount(amount_minor)
        text = _text(description, "Description", 500)
        shop = _text(merchant, "Merchant", 60)
        note = _text(note, "Note", 500, lines=True)
        if transfer_account_id:
            category_id = category_id or _own_accounts_category()
        account = self._family.accounts.get(account_id)
        self._check_writable(account.id)
        rules = self._family.category_rules
        _prepare(rules)
        locked = _sync_plan(self._family)
        with self._family.accounts._write() as session:
            self._family.accounts._row(session, account.id)
            size = Decimal(amount).scaleb(-_exponent(account.currency))
            categorise = _Categoriser(rules, session)
            guess = categorise(text or shop or "", size, account.id, typed=True, shop=shop)
            chosen = (
                self._category(session, category_id, locked) if category_id else guess.category_id
            )
            row = _TxnRow(
                id=new_id(),
                created_at=utc_now(),
                account_id=account.id,
                date=day,
                description=text,
                merchant=shop or (guess.merchant[:60] or None),
                amount_minor=amount,
                currency=account.currency,
            )
            session.add(row)
            session.flush()
            line = _TxnLineRow(
                id=new_id(),
                txn_id=row.id,
                amount_minor=amount,
                currency=account.currency,
                category_id=chosen or None,
                note=note,
            )
            session.add(line)
            if transfer_account_id:
                if not _is_transfer(session, chosen):
                    raise TransactionError("A transfer needs a Transfers category.")
                _link(
                    self._family,
                    session,
                    row,
                    line,
                    transfer_account_id,
                    transfer_amount_minor,
                )
            if not category_id:
                session.flush()
                _file_recurring(self._family, session, account.id, [row.id])
        return self.get(row.id)
