"""Changing and deleting transactions."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .._base import _TransactionStore

if TYPE_CHECKING:
    from datetime import date
    from decimal import Decimal
    from types import EllipsisType
    from typing import Any

    from sqlalchemy.orm import Session

    from .._model import Transaction
    from .._transfers._fx import _Terms

__all__: list[str] = []


class _TransactionChanges(_TransactionStore):
    """Mixin for changes."""

    if TYPE_CHECKING:

        def get(self, transaction_id: str) -> Transaction: ...

    def update(
        self,
        transaction_id: str,
        *,
        date: date | EllipsisType = ...,
        amount_minor: int | EllipsisType = ...,
        description: str | EllipsisType | None = ...,
        merchant: str | EllipsisType | None = ...,
        category_id: str | EllipsisType = ...,
        note: str | EllipsisType | None = ...,
        transfer_account_id: str | EllipsisType | None = ...,
        transfer_amount_minor: int | None = None,
        transfer_fee_minor: int | None = None,
        transfer_rate: Decimal | str | None = None,
        currency: str | EllipsisType = ...,
        transfer_currency: str | None = None,
    ) -> Transaction:
        """Change a transaction. Details left out stay as they are.

        A transfer's date and amount follow on its other side. Naming another account links a new
        other side. None, or a category outside Transfers, removes the link and the entry it made.
        The fee and rate are as for ``add``; left out they stay, and a fee of 0 removes it.

        Raises:
            LockedValueError: If the date or amount of an imported one would change.
            TransactionError: If a detail is not allowed.
            TransactionNotFoundError: If the profile has no such transaction.
            ReadOnlyAccountError: If the account is read-only.
        """
        from penzo._engine import _keys, _rename_keys
        from penzo.categories._plans._plan import _sync_plan

        from .._currency import _recurrency
        from .._errors import LockedValueError, TransactionError
        from .._query._filters import _uncategorised
        from .._refunds._refunds import _check_refunds
        from .._transfers._follow import _follow
        from .._transfers._fx import _Terms
        from .._transfers._transfers import _is_transfer, _partner, _unlink
        from ._values import _amount, _day, _text

        source: dict[str, object] = {}
        if date is not ...:
            source["date"] = _day(date)
        if amount_minor is not ...:
            source["amount_minor"] = _amount(amount_minor)
        if description is not ...:
            source["description"] = _text(description, "Description", 500)
        found_before = self.get(transaction_id)
        self._check_writable(found_before.account_id)
        account = self._family.accounts.get(found_before.account_id)
        locked = _sync_plan(self._family)
        terms = _Terms(transfer_amount_minor, transfer_fee_minor, transfer_rate, transfer_currency)
        with self._family.accounts._write() as session:
            row, line = self._found(session, transaction_id)
            # What it was learned under, before a new merchant name replaces the old.
            named = _rename_keys(self._family, row)
            changed = {k: v for k, v in source.items() if getattr(row, k) != v}
            renamed = merchant is not ... and _text(merchant, "Merchant", 60) != row.merchant
            moved = transfer_account_id is not ... or terms.fee is not None or terms.has_fx
            if row.transfer_received and (changed or renamed or moved):
                raise LockedValueError("Only the sender can change this transfer.")
            recategorised = category_id is not ... and category_id != line.category_id
            if row.fee_of_id and (changed or renamed or moved or recategorised):
                raise LockedValueError("Change the fee on its transfer.")
            if row.statement_id is not None:
                if changed.keys() - {"description"}:
                    raise LockedValueError("An imported date and amount are locked.")
                if "description" in changed:
                    row._override_description(changed.pop("description"))
            for name, value in changed.items():
                setattr(row, name, value)
            line.amount_minor = row.amount_minor
            if currency is not ... and currency != row.currency:
                _recurrency(self._family, account, row, line, currency)
            if merchant is not ...:
                row.merchant = _text(merchant, "Merchant", 60)
            if note is not ...:
                line.note = _text(note, "Note", 500, lines=True)
            # A transaction keeps the category it has, whatever the plan.
            corrected = renamed
            if category_id is not ... and category_id != line.category_id:
                before = line.category_id or _uncategorised()
                line.category_id = self._category(session, category_id, locked)
                corrected = corrected or line.category_id != before
                line.chosen, line.reason = True, "You chose it"
                self._remember(session, _keys(self._family, [row]), line.category_id)
            elif renamed and row.merchant:
                self._remember(session, named, line.category_id, row.merchant)
            if category_id is not ...:
                line.needs_review = False
            if corrected:
                self._mark_reviewed(session)
            if transfer_account_id is not ...:
                found = _partner(session, row)
                if (
                    not found
                    or found[0].account_id != transfer_account_id
                    or (transfer_currency and found[0].currency != transfer_currency)
                ):
                    _unlink(self._family, session, row)
                    if transfer_account_id:
                        self._link_to(session, row, line, transfer_account_id, terms)
            mine = row.transfer_id and not row.transfer_received
            if mine and not _is_transfer(session, line.category_id):
                if transfer_account_id is not ... and transfer_account_id:
                    raise TransactionError("A transfer needs a Transfers category.")
                _unlink(self._family, session, row)
            _follow(self._family, session, row, terms)
            _check_refunds(session, row, line)
        return self.get(transaction_id)

    def _link_to(
        self, session: Session, row: Any, line: Any, account_id: str, terms: _Terms
    ) -> None:
        from .._transfers._transfer_categories import _own_accounts_category
        from .._transfers._transfers import _is_transfer, _link

        if not _is_transfer(session, line.category_id):
            line.category_id = _own_accounts_category()
        _link(self._family, session, row, line, account_id, terms)

    def delete(self, transaction_id: str) -> None:
        """Delete a transaction. Importing its statement again brings an imported one back.

        Deleting one side of a transfer deletes the other too, or only unlinks an imported one.

        Raises:
            LockedValueError: If another profile sent it and it was not imported.
        """
        from penzo.data import utc_now

        from .._errors import LockedValueError
        from .._refunds._refunds import _forget_refunds
        from .._transfers._transfers import _unlink

        self._check_writable(self.get(transaction_id).account_id)
        with self._family.accounts._write() as session:
            row, _ = self._found(session, transaction_id)
            # An imported one is from this account's own statement, whoever sent the money.
            if row.transfer_received and row.statement_id is None:
                raise LockedValueError("Only the sender can delete this transfer.")
            _unlink(self._family, session, row)
            _forget_refunds(session, row.id)
            row.deleted_at = utc_now()
