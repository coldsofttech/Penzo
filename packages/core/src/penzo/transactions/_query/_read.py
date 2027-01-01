"""Reading transactions: one page with its totals, or one transaction."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from penzo.accounts import Account
    from penzo.families import FamilySession

    from .._model import Transaction

__all__: list[str] = []


def _accounts(family: FamilySession, everyone: bool) -> dict[str, Account]:
    """Return the accounts whose transactions can be listed, closed ones included."""
    listed = family.accounts.list(include_closed=True, everyone=everyone)
    return {account.id: account for account in listed}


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
    from penzo._db._vault_migrations._tables._link_tables import _PairedRow
    from penzo._db._vault_migrations._tables._profile_tables import _ProfileRow

    from .._model import Transaction
    from .._transfers._fx import _rate
    from ._filters import _uncategorised
    from ._pick import _pick

    picked = _pick(
        session,
        accounts,
        conditions,
        sort=sort,
        descending=descending,
        offset=offset,
        limit=limit,
    )
    parent = aliased(_CategoryRow)
    other, there = aliased(_TxnRow), aliased(_AccountRow)
    # The fee entry of this side, and of the other one.
    fee, their_fee = aliased(_TxnRow), aliased(_TxnRow)
    query = select(
        _TxnRow,
        _TxnLineRow,
        _CategoryRow.name,
        parent.name,
        other,
        there,
        _ProfileRow.name,
        fee.id,
        func.coalesce(fee.amount_minor, their_fee.amount_minor),
    ).select_from(_TxnRow)
    query = query.join(_TxnLineRow, _TxnLineRow.txn_id == _TxnRow.id)
    query = query.where(_TxnLineRow.id.in_(picked))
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
    for entry, sender in ((fee, _TxnRow), (their_fee, other)):
        query = query.outerjoin(
            entry, and_(entry.fee_of_id == sender.id, entry.deleted_at.is_(None))
        )
    from penzo.statements._view import _viewable

    found = []
    paired = set(session.scalars(select(_PairedRow.transfer_id)))
    place = {line_id: index for index, line_id in enumerate(picked)}
    results = sorted(session.execute(query).all(), key=lambda result: place[result[1].id])
    wanted = {result[0].statement_id for result in results if result[0].statement_id}
    # ``accounts`` holds everyone's only when the admin lists everyone's.
    viewable = _viewable(session, wanted, set(accounts))
    for result in results:
        row, line, name, above, partner, linked, holder, fee_id, charged = result
        account = accounts[row.account_id]
        theirs = linked is not None and linked.profile_id != account.profile_id
        cost = -charged if linked and charged else None
        rate = _rate(row, partner if linked else None, cost)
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
                reason=line.reason,
                needs_review=line.needs_review,
                imported=row.statement_id is not None,
                editable=account.profile_id == owner and not account.read_only,
                transfer_id=row.transfer_id,
                transfer_account_id=linked.id if linked else None,
                transfer_account_name=_named(linked, holder if theirs else None),
                transfer_amount_minor=partner.amount_minor if linked else None,
                transfer_currency=partner.currency if linked else None,
                transfer_received=row.transfer_received,
                transfer_fee_minor=cost,
                transfer_rate=rate,
                fee_id=fee_id,
                fee_of_id=row.fee_of_id,
                has_statement=row.statement_id in viewable,
                transfer_other_kept=partner is not None
                and (
                    partner.statement_id is not None
                    or row.transfer_id in paired
                    or not (partner.transfer_received or (linked and linked.profile_id == owner))
                ),
            )
        )
    from .._refunds._refunds import _with_refunds

    return _with_refunds(session, accounts, found)
