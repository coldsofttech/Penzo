"""The transfers between your own accounts over a period."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    import datetime as dt

    from penzo.families import FamilySession

    from ._transfer_model import Transfer, TransferRoute, TransferSummary

__all__: list[str] = []


def _transfers(
    family: FamilySession,
    date_from: dt.date | None,
    date_to: dt.date | None,
    everyone: bool,
    limit: int,
    by_route: bool,
) -> TransferSummary:
    """Return the latest transfers whose two sides are both in the accounts asked for."""
    from .._errors import TransactionError, TransactionLimitError
    from ._transfer_model import TransferSummary, TransferTotal

    if by_route and not family._families._money_breakdowns():
        raise TransactionLimitError("Transfers by route need Pro.")
    if not 1 <= limit <= 50:
        raise TransactionError("Ask for between 1 and 50 transfers")
    found = _found(family, date_from, date_to, everyone)
    totals: dict[str, int] = {}
    for each in found:
        totals[each.currency] = totals.get(each.currency, 0) + each.amount_minor
    return TransferSummary(
        tuple(found[:limit]),
        tuple(TransferTotal(*total) for total in sorted(totals.items())),
        _routes(found) if by_route else (),
    )


def _found(
    family: FamilySession, date_from: dt.date | None, date_to: dt.date | None, everyone: bool
) -> list[Transfer]:
    """Return every transfer of the period, newest first, seen from the side that paid."""
    from sqlalchemy import and_, select
    from sqlalchemy.orm import aliased

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow
    from penzo._db._vault_migrations._tables._profile_tables import _ProfileRow

    from .._query._read import _accounts, _named
    from ._transfer_model import Transfer

    accounts = _accounts(family, everyone)
    other = aliased(_TxnRow)
    conditions = [
        _TxnRow.account_id.in_(list(accounts)),
        other.account_id.in_(list(accounts)),
        _TxnRow.amount_minor < 0,
        _TxnRow.deleted_at.is_(None),
    ]
    if date_from is not None:
        conditions.append(_TxnRow.date >= date_from)
    if date_to is not None:
        conditions.append(_TxnRow.date <= date_to)
    query = (
        select(
            _TxnRow.id,
            _TxnRow.date,
            _TxnRow.account_id,
            other.account_id,
            _TxnRow.amount_minor,
            _TxnRow.currency,
        )
        .join(
            other,
            and_(
                other.transfer_id == _TxnRow.transfer_id,
                other.id != _TxnRow.id,
                other.deleted_at.is_(None),
            ),
        )
        .where(*conditions)
        .order_by(_TxnRow.date.desc(), _TxnRow.id.desc())
    )
    with family._sessions()() as session:
        rows = session.execute(query).all()
        owners: dict[str, str] = {}
        if everyone:
            people = select(_ProfileRow.id, _ProfileRow.name)
            owners = {
                each: name for each, name in session.execute(people) if each != family.profile_id
            }

    def _name(account_id: str) -> Any:
        account = accounts[account_id]
        return _named(account, owners.get(account.profile_id))

    return [
        Transfer(key, day, out, _name(out), to, _name(to), -amount, currency)
        for key, day, out, to, amount, currency in rows
    ]


def _routes(found: list[Transfer]) -> tuple[TransferRoute, ...]:
    """Add up the transfers for each pair of accounts, the largest first."""
    from ._transfer_model import TransferRoute

    routes: dict[tuple[str, str, str], list[Any]] = {}
    for each in found:
        key = (each.from_account_id, each.to_account_id, each.currency)
        route = routes.setdefault(key, [each, 0, 0])
        route[1] += each.amount_minor
        route[2] += 1
    return tuple(
        TransferRoute(
            first.from_account_id,
            first.from_account_name,
            first.to_account_id,
            first.to_account_name,
            first.currency,
            amount,
            count,
        )
        for first, amount, count in sorted(routes.values(), key=lambda route: -route[1])
    )
