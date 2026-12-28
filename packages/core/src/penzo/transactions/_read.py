"""Reading transactions: one page with its totals, or one transaction."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from penzo.accounts import Account
    from penzo.family._session import FamilySession

    from ._model import CurrencyTotals, Transaction

__all__: list[str] = []


def _accounts(family: FamilySession, everyone: bool) -> dict[str, Account]:
    """Return the accounts whose transactions can be listed, closed ones included."""
    listed = family.accounts.list(include_closed=True, everyone=everyone)
    return {account.id: account for account in listed}


def _scoped(query: Any, account_ids: list[str], conditions: list[Any]) -> Any:
    """Join each transaction to its line, within the accounts and conditions given."""
    from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow, _TxnRow

    return query.join(_TxnLineRow, _TxnLineRow.txn_id == _TxnRow.id).where(
        _TxnRow.account_id.in_(account_ids), _TxnRow.deleted_at.is_(None), *conditions
    )


def _totals(
    session: Session, account_ids: list[str], conditions: list[Any], *, everyone: bool = False
) -> tuple[CurrencyTotals, ...]:
    from sqlalchemy import and_, case, func, select

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow

    from ._model import CurrencyTotals

    amount = _TxnRow.amount_minor
    counted = _counted(everyone)
    query = select(
        _TxnRow.currency,
        func.sum(case((and_(counted, amount > 0), amount), else_=0)),
        func.sum(case((and_(counted, amount < 0), amount), else_=0)),
        func.count(),
    ).select_from(_TxnRow)
    query = _scoped(query, account_ids, conditions).group_by(_TxnRow.currency)
    rows = session.execute(query.order_by(_TxnRow.currency))
    return tuple(CurrencyTotals(*row) for row in rows)


def _counted(everyone: bool) -> Any:
    """Whether a transaction is money in or out, over transactions joined to their line."""
    from sqlalchemy import and_, func, or_

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow, _TxnRow

    from ._transfers import _own_accounts_category

    # Moving your own money is neither earning nor spending it.
    # A transfer to another profile is each person's spending and income, not the family's.
    unlinked = _TxnRow.transfer_id.is_(None)
    return and_(
        unlinked if everyone else or_(unlinked, _to_another_profile()),
        func.coalesce(_TxnLineRow.category_id, "") != _own_accounts_category(),
    )


def _to_another_profile() -> Any:
    """Whether a transaction's other side belongs to a different profile."""
    from sqlalchemy import exists, select
    from sqlalchemy.orm import aliased

    from penzo._db._vault_migrations._tables._ledger_tables import _AccountRow, _TxnRow

    other = aliased(_TxnRow)
    here, there = aliased(_AccountRow), aliased(_AccountRow)
    query = (
        select(other.id)
        .join(there, there.id == other.account_id)
        .join(here, here.id == _TxnRow.account_id)
        .where(
            other.transfer_id == _TxnRow.transfer_id,
            other.id != _TxnRow.id,
            other.deleted_at.is_(None),
            here.profile_id != there.profile_id,
        )
    )
    return exists(query.correlate(_TxnRow))


def _named(account: Any, owner: str | None) -> str | None:
    """Return an account's name, with its owner's when that is another profile."""
    if account is None:
        return None
    return f"{account.name} ({owner})" if owner else str(account.name)


def _rows(
    session: Session,
    accounts: dict[str, Account],
    conditions: list[Any],
    *,
    owner: str,
    sort: str = "date",
    descending: bool = True,
    offset: int = 0,
    limit: int = 1,
) -> tuple[Transaction, ...]:
    from sqlalchemy import and_, func, select
    from sqlalchemy.orm import aliased

    from penzo._db._vault_migrations._tables._category_tables import _CategoryRow
    from penzo._db._vault_migrations._tables._ledger_tables import (
        _AccountRow,
        _TxnLineRow,
        _TxnRow,
    )
    from penzo.profiles._table import _ProfileRow

    from ._filters import _uncategorised
    from ._model import Transaction
    from ._sort import _order

    parent = aliased(_CategoryRow)
    other, there = aliased(_TxnRow), aliased(_AccountRow)
    query = select(
        _TxnRow, _TxnLineRow, _CategoryRow.name, parent.name, other, there, _ProfileRow.name
    ).select_from(_TxnRow)
    query = _scoped(query, list(accounts), conditions)
    chosen = func.coalesce(_TxnLineRow.category_id, _uncategorised())
    query = query.outerjoin(_CategoryRow, _CategoryRow.id == chosen)
    query = query.outerjoin(parent, parent.id == _CategoryRow.parent_id)
    query = query.outerjoin(
        other,
        and_(
            other.transfer_id == _TxnRow.transfer_id,
            other.id != _TxnRow.id,
            other.deleted_at.is_(None),
        ),
    )
    query = query.outerjoin(there, and_(there.id == other.account_id, there.deleted_at.is_(None)))
    query = query.outerjoin(_ProfileRow, _ProfileRow.id == there.profile_id)
    order = (*_order(sort, accounts, _CategoryRow, parent), _TxnRow.id)
    query = query.order_by(*(each.desc() if descending else each.asc() for each in order))
    found = []
    for result in session.execute(query.offset(offset).limit(limit)):
        row, line, name, above, partner, linked, holder = result
        account = accounts[row.account_id]
        theirs = linked is not None and linked.profile_id != account.profile_id
        found.append(
            Transaction(
                id=row.id,
                account_id=row.account_id,
                account_name=account.name,
                date=row.date,
                description=row.description or "",
                original_description=row.original_description,
                amount_minor=row.amount_minor,
                currency=row.currency,
                merchant=row.merchant,
                category_id=line.category_id or _uncategorised(),
                category_name=f"{above} / {name}" if above else name or "",
                note=line.note,
                imported=row.statement_id is not None,
                editable=account.profile_id == owner and not account.read_only,
                transfer_id=row.transfer_id,
                transfer_account_id=linked.id if linked else None,
                transfer_account_name=_named(linked, holder if theirs else None),
                transfer_amount_minor=partner.amount_minor if linked else None,
                transfer_received=row.transfer_received,
                transfer_other_kept=partner is not None
                and (
                    partner.statement_id is not None
                    or not (partner.transfer_received or (linked and linked.profile_id == owner))
                ),
            )
        )
    return tuple(found)
