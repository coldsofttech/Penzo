"""A row the bank's ID shows is saved already cannot be saved again."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

import pytest

from penzo.importers import ColumnMapping, StatementError

if TYPE_CHECKING:
    from penzo.families import FamilySession

_FILE = b"Date,Description,Amount,ID\n01/09/2026,Coffee,-3.00,tx_1\n"
_MAPPING = ColumnMapping("Date", "Description", amount="Amount", transaction_id="ID")


def test_a_saved_bank_id_is_blocked_and_refused(session: FamilySession) -> None:
    account = session.accounts.create(
        "Main", "savings", "GBP", institution="Monzo", country="GB"
    ).id
    importers = session.importers
    first = importers.read(account, _FILE, file_name="a.csv", mapping=_MAPPING)
    importers.commit(first)

    again = importers.read(account, _FILE, file_name="a.csv", mapping=_MAPPING)
    (row,) = again.rows
    assert (row.duplicate, row.include, row.blocked) == (True, False, True)

    forced = replace(again, rows=(replace(row, include=True, blocked=False),))
    with pytest.raises(StatementError, match="already saved"):
        importers.commit(forced)
