"""Opening the statement a transaction was imported from, and who may."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from penzo.importers import StatementError

if TYPE_CHECKING:
    import penzo
    from penzo.families import FamilySession

_CSV = b"Date,Description,Amount\n02/02/2026,Coffee,-3.50\n"


def _import(session: FamilySession) -> str:
    """Import into a new account and return the transaction's id."""
    account = session.accounts.create("Main", "current", "GBP", institution="Monzo", country="GB")
    staged = session.importers.read(account.id, _CSV, file_name="feb.csv")
    session.importers.commit(staged)
    return session.transactions.list().items[0].id


def test_the_original_opens_from_its_transaction(session: FamilySession) -> None:
    transaction = _import(session)

    assert session.transactions.list().items[0].has_statement
    found = session.statements.open(transaction)
    assert (found.file_name, found.data, found.password) == ("feb.csv", _CSV, None)


def test_an_entry_added_by_hand_has_no_statement(session: FamilySession) -> None:
    account = session.accounts.create("Purse", "cash", "GBP")
    session.transactions.add(account.id, date(2026, 1, 1), -100)
    (row,) = session.transactions.list().items

    assert not row.has_statement
    with pytest.raises(StatementError, match="no statement"):
        session.statements.open(row.id)


def test_a_shared_file_is_only_for_who_sees_every_account(
    c: penzo.Client, session: FamilySession
) -> None:
    mine = _import(session)
    ravi = session.profiles.create("Ravi", "adult", date_of_birth=date(1992, 1, 1)).id
    temporary = session.profiles.reset_password(ravi)
    with c.families.login("Smith", temporary, ravi) as member:
        member.change_password(temporary, "ravis-own-password")
        theirs = _import(member)

        (row,) = member.transactions.list().items
        assert not row.has_statement
        for transaction in (theirs, mine):
            with pytest.raises(StatementError, match="no statement"):
                member.statements.open(transaction)

    # The admin sees both accounts.
    assert session.statements.open(mine).data == _CSV
    assert session.statements.open(theirs).data == _CSV
