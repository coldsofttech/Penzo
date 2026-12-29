"""Adding transactions."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .._base import _TransactionStore

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date
    from decimal import Decimal
    from typing import Any

    from sqlalchemy.orm import Session

    from penzo._engine._categorise import _Categoriser
    from penzo.accounts import Account

    from .._model import NewTransaction, Transaction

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
        transfer_fee_minor: int | None = None,
        transfer_rate: Decimal | str | None = None,
        currency: str | None = None,
        transfer_currency: str | None = None,
    ) -> Transaction:
        """Add a transaction by hand, in one of the account's currencies.

        A category and merchant left out are filled in from the description.

        Args:
            amount_minor: Money out is negative, money in is positive.
            transfer_account_id: Your other account, to record both sides of a transfer.
                The category is then Transfers, "Between my accounts" unless one is given.
            transfer_amount_minor: The size in the other account's currency, if it differs.
            transfer_fee_minor: A fee between currencies, in the sending account's minor
                units. It is part of the amount sent, and counts as spending.
            transfer_rate: What one unit sent buys, instead of ``transfer_amount_minor``.
            currency: One of the account's currencies. Its main one if left out.
            transfer_currency: The other account's currency, if not the same or its main one.
                Naming the account itself exchanges between two of its currencies.

        Raises:
            TransactionError: If a detail is not allowed.
            AccountNotFoundError: If the profile has no such account.
            ReadOnlyAccountError: If the account is read-only.
        """
        from penzo._engine._categorise import _Categoriser, _prepare
        from penzo._engine._recurring import _file_recurring
        from penzo.categories._plans._plan import _sync_plan

        from .._errors import TransactionError
        from .._model import NewTransaction
        from .._transfers._fx import _Terms
        from .._transfers._transfer_categories import _own_accounts_category
        from .._transfers._transfers import _is_transfer, _link
        from ._values import _checked

        given = NewTransaction(date, amount_minor, description, merchant, category_id, note)
        entry = _checked(given)
        terms = _Terms(transfer_amount_minor, transfer_fee_minor, transfer_rate, transfer_currency)
        if transfer_account_id:
            category_id = category_id or _own_accounts_category()
        elif terms.has_fx or transfer_currency:
            raise TransactionError("Only a transfer has a fee or rate.")
        account = self._writable(account_id)
        rules = self._family.category_rules
        _prepare(rules)
        locked = _sync_plan(self._family)
        with self._family.accounts._write() as session:
            self._family.accounts._row(session, account.id)
            categorise = _Categoriser(rules, session)
            chosen = self._category(session, category_id, locked) if category_id else None
            row, line = self._insert(session, account, categorise, entry, chosen, currency)
            if transfer_account_id:
                if not _is_transfer(session, line.category_id):
                    raise TransactionError("A transfer needs a Transfers category.")
                _link(self._family, session, row, line, transfer_account_id, terms)
            if not category_id:
                session.flush()
                _file_recurring(self._family, session, account.id, [row.id])
        return self.get(row.id)

    def add_many(self, account_id: str, entries: Iterable[NewTransaction]) -> int:
        """Add many transactions to one account at once, and return how many.

        Much faster than calling ``add`` for each. All are added, or none. Transfers are added
        one at a time with ``add``.

        Raises:
            TransactionError: If a detail is not allowed.
            AccountNotFoundError: If the profile has no such account.
            ReadOnlyAccountError: If the account is read-only.
        """
        from penzo._engine._categorise import _Categoriser, _prepare
        from penzo._engine._recurring import _file_recurring
        from penzo.categories._plans._plan import _sync_plan

        from ._values import _checked

        checked = [_checked(entry) for entry in entries]
        account = self._writable(account_id)
        if not checked:
            return 0
        rules = self._family.category_rules
        _prepare(rules)
        locked = _sync_plan(self._family)
        allowed: dict[str, str] = {}
        uncategorised: list[str] = []
        with self._family.accounts._write() as session:
            self._family.accounts._row(session, account.id)
            categorise = _Categoriser(rules, session)
            for entry in checked:
                wanted = entry.category_id
                if wanted and wanted not in allowed:
                    allowed[wanted] = self._category(session, wanted, locked)
                chosen = allowed[wanted] if wanted else None
                row, _ = self._insert(session, account, categorise, entry, chosen, entry.currency)
                if not wanted:
                    uncategorised.append(row.id)
            session.flush()
            _file_recurring(self._family, session, account.id, uncategorised)
        return len(checked)

    def _writable(self, account_id: str) -> Account:
        from penzo.accounts import ReadOnlyAccountError

        account = self._family.accounts.get(account_id)
        if account.read_only:
            raise ReadOnlyAccountError("This account is read-only on the current plan.")
        return account

    def _insert(
        self,
        session: Session,
        account: Account,
        categorise: _Categoriser,
        entry: NewTransaction,
        category_id: str | None,
        currency: str | None = None,
    ) -> tuple[Any, Any]:
        """Write one checked transaction, and return its row and its line."""
        from decimal import Decimal

        from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow, _TxnRow
        from penzo.data import new_id, utc_now
        from penzo.money._currency import _exponent

        from .._currency import _chosen_currency

        code = _chosen_currency(self._family, account, currency)
        text, shop = entry.description, entry.merchant
        size = Decimal(entry.amount_minor).scaleb(-_exponent(code))
        guess = categorise(text or shop or "", size, account.id, typed=True, shop=shop)
        chosen = category_id or guess.category_id
        row = _TxnRow(
            id=new_id(),
            created_at=utc_now(),
            account_id=account.id,
            date=entry.date,
            description=text,
            merchant=shop or (guess.merchant[:60] or None),
            amount_minor=entry.amount_minor,
            currency=code,
        )
        session.add(row)
        session.flush()
        line = _TxnLineRow(
            id=new_id(),
            txn_id=row.id,
            amount_minor=entry.amount_minor,
            currency=code,
            category_id=chosen or None,
            note=entry.note,
        )
        session.add(line)
        return row, line
