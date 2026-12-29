"""The two sides of a transfer between the profile's own accounts.

Both sides share a ``transfer_id``. All of this runs inside the caller's write, so a transfer
is saved whole or not at all.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from ._transfer_categories import (
    _family_category,
    _others_category,
    _own_accounts_category,
)

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from penzo.family._session import FamilySession

__all__: list[str] = []


def _is_paired(session: Session, transfer_id: str) -> bool:
    """Say whether a transfer joined two entries that were already there."""
    from penzo._db._vault_migrations._tables._link_tables import _PairedRow

    return session.get(_PairedRow, transfer_id) is not None


def _is_transfer(session: Session, category_id: str | None) -> bool:
    """Say whether a category is Transfers or one of its subcategories."""
    from penzo._db._vault_migrations._tables._category_tables import _CategoryRow
    from penzo.categories._seed import _key_id

    if category_id is None:
        return False
    top = _key_id("transfers")
    row = session.get(_CategoryRow, category_id)
    return row is not None and top in (row.id, row.parent_id)


def _partner(session: Session, row: Any) -> tuple[Any, Any] | None:
    """Return the other side of a transfer and its line, if there is one."""
    from sqlalchemy import select

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow, _TxnRow

    if row.transfer_id is None:
        return None
    query = (
        select(_TxnRow, _TxnLineRow)
        .join(_TxnLineRow, _TxnLineRow.txn_id == _TxnRow.id)
        .where(
            _TxnRow.transfer_id == row.transfer_id,
            _TxnRow.id != row.id,
            _TxnRow.deleted_at.is_(None),
        )
    )
    found = session.execute(query).first()
    return None if found is None else (found[0], found[1])


def _owned(family: FamilySession, session: Session, account_id: str) -> bool:
    from penzo._db._vault_migrations._tables._ledger_tables import _AccountRow

    account = session.get(_AccountRow, account_id)
    return account is not None and account.profile_id == family.profile_id


def _other_size(row: Any, currency: str, received: int | None) -> int:
    """Return the other side's amount, signed the opposite way."""
    from ._errors import TransactionError
    from ._values import _amount

    if currency == row.currency:
        size = abs(int(row.amount_minor))
    elif received is None:
        raise TransactionError(f"Enter the amount in {currency} for the other account.")
    else:
        size = abs(int(_amount(received)))
    return -size if row.amount_minor > 0 else size


def _check_other(family: FamilySession, session: Session, account_id: str) -> None:
    """Refuse to change the other side of a transfer in a read-only account."""
    from penzo._db._vault_migrations._tables._ledger_tables import _AccountRow
    from penzo.accounts import ReadOnlyAccountError

    row = session.get_one(_AccountRow, account_id)
    if family.accounts._to_accounts([row])[0].read_only:
        raise ReadOnlyAccountError("The other account is read-only on the current plan.")


def _destination(family: FamilySession, session: Session, account_id: str) -> tuple[Any, bool]:
    """Return the account to send to, and whether it is another profile's."""
    from penzo.accounts import AccountNotFoundError
    from penzo.data import parse_id

    wanted = parse_id(account_id)
    if _owned(family, session, wanted):
        account = family.accounts.get(wanted)
        family.transactions._check_writable(account.id)
        family.accounts._row(session, account.id)
        return account, False
    for target in family.accounts.transfer_targets():
        if target.id == wanted:
            return target, True
    raise AccountNotFoundError("Account not found.")


def _link(
    family: FamilySession,
    session: Session,
    row: Any,
    line: Any,
    account_id: str,
    received: int | None,
) -> None:
    """Add the other side of ``row`` to another account, and link the two."""
    from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow, _TxnRow
    from penzo.data import new_id, utc_now

    from ._errors import TransactionError

    account, theirs = _destination(family, session, account_id)
    if account.id == row.account_id:
        raise TransactionError("A transfer needs two different accounts.")
    if theirs:
        line.category_id = _family_category()
    elif line.category_id in (_family_category(), _others_category()):
        line.category_id = _own_accounts_category()
    amount = _other_size(row, account.currency, received)
    row.transfer_id = new_id()
    row.merchant = None
    other = _TxnRow(
        id=new_id(),
        created_at=utc_now(),
        account_id=account.id,
        date=row.date,
        **row._wording(),
        amount_minor=amount,
        currency=account.currency,
        transfer_id=row.transfer_id,
        transfer_received=theirs,
    )
    session.add(other)
    session.flush()
    session.add(
        _TxnLineRow(
            id=new_id(),
            txn_id=other.id,
            amount_minor=amount,
            currency=account.currency,
            category_id=line.category_id,
        )
    )


def _unlink(family: FamilySession, session: Session, row: Any) -> None:
    """Break a transfer. The entry it made goes too, unless it has since been imported."""
    from penzo.data import utc_now

    found = _partner(session, row)
    paired = row.transfer_id is not None and _is_paired(session, row.transfer_id)
    row.transfer_id = None
    if found is None:
        return
    other = found[0]
    made = other.transfer_received or _owned(family, session, other.account_id)
    if other.statement_id is None and made and not paired:
        _check_other(family, session, other.account_id)
        other.deleted_at = utc_now()
    other.transfer_id = None
    other.transfer_received = False


def _follow(family: FamilySession, session: Session, row: Any, received: int | None) -> None:
    """Carry a changed date or amount over to the other side. Imported values stay."""
    found = _partner(session, row)
    if found is None or row.transfer_received or _is_paired(session, row.transfer_id):
        return
    other, line = found
    made = other.transfer_received or _owned(family, session, other.account_id)
    if other.statement_id is not None or not made:
        return
    changes: dict[str, object] = {"date": row.date}
    if other.currency == row.currency or received is not None:
        changes["amount_minor"] = _other_size(row, other.currency, received)
    changed = {k: v for k, v in changes.items() if getattr(other, k) != v}
    if not changed:
        return
    _check_other(family, session, other.account_id)
    for name, value in changed.items():
        setattr(other, name, value)
    line.amount_minor = other.amount_minor
