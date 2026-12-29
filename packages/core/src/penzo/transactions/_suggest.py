"""Finding opposite amounts that look like one transfer."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from penzo.family._session import FamilySession

    from ._link_model import TransferSuggestion

__all__: list[str] = []


def _suggestions(
    family: FamilySession, session: Session, days: int
) -> tuple[TransferSuggestion, ...]:
    """Pair the profile's payments with money received, closest dates first.

    Each entry appears once. Money received in another profile's account is included only
    while transfers between family accounts are on.
    """
    from sqlalchemy import and_, exists, func, or_, select
    from sqlalchemy.orm import aliased

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow
    from penzo._db._vault_migrations._tables._link_tables import _DismissedRow, _RefundRow

    from ._link_model import TransferSuggestion

    mine = {each.id: each for each in family.accounts.list(include_closed=True)}
    mine = {key: each for key, each in mine.items() if not each.read_only}
    family_names = {
        each.id: f"{each.name} ({each.owner_name})" for each in family.accounts.transfer_targets()
    }
    out, received = aliased(_TxnRow), aliased(_TxnRow)
    gap = func.abs(func.julianday(received.date) - func.julianday(out.date))

    def _linked(row: Any) -> Any:
        query = select(_RefundRow.refund_id).where(
            or_(_RefundRow.refund_id == row.id, _RefundRow.payment_id == row.id)
        )
        return exists(query.correlate(row))

    turned_down = select(_DismissedRow.out_id).where(
        _DismissedRow.out_id == out.id, _DismissedRow.in_id == received.id
    )
    query = (
        select(out, received)
        .join(
            received,
            and_(
                received.amount_minor == -out.amount_minor,
                received.currency == out.currency,
                received.account_id != out.account_id,
            ),
        )
        .where(
            out.account_id.in_(list(mine)),
            received.account_id.in_([*mine, *family_names]),
            out.amount_minor < 0,
            out.transfer_id.is_(None),
            received.transfer_id.is_(None),
            out.deleted_at.is_(None),
            out.fee_of_id.is_(None),
            received.deleted_at.is_(None),
            received.fee_of_id.is_(None),
            gap <= days,
            ~_linked(out),
            ~_linked(received),
            ~exists(turned_down.correlate(out, received)),
        )
        .order_by(gap, out.date.desc(), out.id, received.id)
    )
    used: set[str] = set()
    found = []
    for paid, got in session.execute(query):
        if paid.id in used or got.id in used:
            continue
        used.update((paid.id, got.id))
        theirs = got.account_id not in mine
        account = None if theirs else mine[got.account_id]
        found.append(
            TransferSuggestion(
                out_id=paid.id,
                in_id=got.id,
                date=paid.date,
                in_date=got.date,
                from_account_name=mine[paid.account_id].name,
                to_account_name=family_names[got.account_id] if account is None else account.name,
                from_description=paid.description or paid.merchant or "",
                to_description="" if theirs else got.description or got.merchant or "",
                amount_minor=got.amount_minor,
                currency=got.currency,
                card_payment=account is not None and account.type == "credit",
                to_family=theirs,
            )
        )
    found.sort(key=lambda each: (each.date, each.out_id), reverse=True)
    return tuple(found)
