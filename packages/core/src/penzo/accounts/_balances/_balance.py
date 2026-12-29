"""The opening balance an owner gives, and what an account holds since."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from datetime import date

    from sqlalchemy.orm import Session

    from penzo._db._vault_migrations._tables._ledger_tables import _AccountRow

    from .._model import CurrencyBalance

__all__: list[str] = []


def _check_opening(balance: object, day: object) -> tuple[int | None, date | None]:
    """Return a valid opening balance and its date, or neither."""
    from datetime import date, datetime

    from penzo.importers._rows._values import _LARGEST

    from .._errors import AccountError

    if balance is None and day is None:
        return None, None
    if balance is None or day is None:
        raise AccountError("An opening balance needs both an amount and a date.")
    if type(balance) is not int or abs(balance) > _LARGEST:
        raise AccountError("The opening balance is not a valid amount.")
    if not isinstance(day, date) or isinstance(day, datetime):
        raise AccountError("The opening balance needs a valid date.")
    return balance, day


def _set_opening(row: _AccountRow, balance: object, day: object) -> None:
    """Change the opening balance. An ``...`` keeps what the account has."""
    if balance is ... and day is ...:
        return
    row.opening_minor, row.opening_date = _check_opening(
        row.opening_minor if balance is ... else balance,
        row.opening_date if day is ... else day,
    )


def _balances(
    session: Session, account_ids: list[str]
) -> tuple[dict[str, tuple[int, date | None]], dict[str, tuple[int, date]]]:
    """Return the current balances, and the net of transactions where there is no opening.

    Each is an amount and its date, by account. A balance is the opening balance plus what
    happened after its date: transactions up to then are already part of it. An account with
    no opening balance has a net instead, once it has a transaction.
    """
    from sqlalchemy import and_, func, or_, select

    from penzo._db._vault_migrations._tables._ledger_tables import _AccountRow, _TxnRow

    counted = and_(
        _TxnRow.account_id == _AccountRow.id,
        _TxnRow.currency == _AccountRow.currency,
        or_(_AccountRow.opening_date.is_(None), _TxnRow.date > _AccountRow.opening_date),
        _TxnRow.deleted_at.is_(None),
        _TxnRow.fee_of_id.is_(None),
    )
    query = (
        select(
            _AccountRow.id,
            _AccountRow.opening_minor,
            _AccountRow.opening_date,
            func.coalesce(func.sum(_TxnRow.amount_minor), 0),
            func.max(_TxnRow.date),
        )
        .outerjoin(_TxnRow, counted)
        .where(_AccountRow.id.in_(account_ids))
        .group_by(_AccountRow.id)
    )
    balances: dict[str, tuple[int, date | None]] = {}
    nets: dict[str, tuple[int, date]] = {}
    for account_id, opening, day, moved, latest in session.execute(query):
        if opening is not None:
            balances[account_id] = (opening + moved, latest or day)
        elif latest is not None:
            nets[account_id] = (moved, latest)
    return balances, nets


def _other_currencies(profile_id: str | None) -> Any:
    """Query the other currencies of accounts, of one profile or of them all."""
    from sqlalchemy import select

    from penzo._db._vault_migrations._tables._currency_tables import _AccountCurrencyRow
    from penzo._db._vault_migrations._tables._ledger_tables import _AccountRow

    query = select(_AccountCurrencyRow.currency).join(
        _AccountRow, _AccountRow.id == _AccountCurrencyRow.account_id
    )
    query = query.where(_AccountRow.deleted_at.is_(None))
    if profile_id:
        query = query.where(_AccountRow.profile_id == profile_id)
    return query.distinct()


def _other_balances(
    session: Session, account_ids: list[str]
) -> dict[str, tuple[CurrencyBalance, ...]]:
    """Return each account's other currencies and what it holds in them, by account."""
    from dataclasses import replace

    from sqlalchemy import and_, func, or_, select

    from penzo._db._vault_migrations._tables._currency_tables import _AccountCurrencyRow
    from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow

    from .._model import CurrencyBalance

    held = _AccountCurrencyRow
    counted = and_(
        _TxnRow.account_id == held.account_id,
        _TxnRow.currency == held.currency,
        or_(held.opening_date.is_(None), _TxnRow.date > held.opening_date),
        _TxnRow.deleted_at.is_(None),
        _TxnRow.fee_of_id.is_(None),
    )
    query = (
        select(
            held.account_id,
            held.currency,
            held.opening_minor,
            held.opening_date,
            func.coalesce(func.sum(_TxnRow.amount_minor), 0),
            func.max(_TxnRow.date),
        )
        .outerjoin(_TxnRow, counted)
        .where(held.account_id.in_(account_ids))
        .group_by(held.account_id, held.currency)
        .order_by(held.account_id, held.created_at, held.currency)
    )
    found: dict[str, list[CurrencyBalance]] = {}
    for account_id, currency, opening, day, moved, latest in session.execute(query):
        entry = CurrencyBalance(currency, opening, day)
        if opening is not None:
            entry = replace(entry, balance_minor=opening + moved, balance_date=latest or day)
        elif latest is not None:
            entry = replace(entry, net_minor=moved, net_date=latest)
        found.setdefault(account_id, []).append(entry)
    return {account_id: tuple(entries) for account_id, entries in found.items()}
