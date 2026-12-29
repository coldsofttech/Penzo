"""The order a layout is resolved in: saved format, bank profile, detection."""

from __future__ import annotations

from typing import TYPE_CHECKING

from penzo.importers import ColumnMapping

if TYPE_CHECKING:
    from penzo.families import FamilySession

_DATA = b"DATE,Description,Amount,Note\n01/02/2025,Shop,-5.00,x\n"
_COLUMNS = ["Date", "Description", "Amount", "Note"]
_MAPPING = ColumnMapping("Date", "Note", amount="Amount")


def _account(session: FamilySession, account_type: str = "savings") -> str:
    accounts = session.accounts
    return accounts.create("Main", account_type, "GBP", institution="Monzo", country="GB").id


def test_saved_format_comes_first_and_the_banks_own_wins(session: FamilySession) -> None:
    account = _account(session)
    importers = session.importers
    before = importers.read(account, _DATA, file_name="a.csv")
    assert (before.layout, before.format_id) == ("detected", None)

    own = importers.formats.save(account, "Own", _MAPPING, _COLUMNS, institution="monzo")
    importers.formats.save(account, "Any", _MAPPING, _COLUMNS)
    staged = importers.read(account, _DATA, file_name="a.csv")

    assert (staged.layout, staged.format_id) == ("saved", own.id)
    assert (staged.mapping.date, staged.mapping.description) == ("DATE", "Note")
    chosen = importers.read(account, _DATA, file_name="a.csv", mapping=before.mapping)
    assert (chosen.layout, chosen.format_id) == ("chosen", None)


def test_the_latest_saved_wins_and_other_formats_are_ignored(session: FamilySession) -> None:
    account = _account(session)
    formats = session.importers.formats
    formats.save(account, "First", _MAPPING, _COLUMNS)
    formats.save(account, "Second", _MAPPING, _COLUMNS)
    first = formats.save(account, "First", _MAPPING, _COLUMNS)
    formats.save(account, "Pdf", _MAPPING, _COLUMNS, file_type="pdf")
    formats.save(account, "Card", _MAPPING, _COLUMNS, account_type="credit")
    formats.save(account, "Other", _MAPPING, _COLUMNS, institution="HSBC")

    assert session.importers.read(account, _DATA, file_name="a.csv").format_id == first.id


def test_a_saved_sign_is_kept_on_a_card(session: FamilySession) -> None:
    account = _account(session, "credit")
    data = b"Date,Description,Amount,Note\n01/02/2025,Shop,5.00,x\n02/02/2025,Cafe,3.00,y\n"
    session.importers.formats.save(account, "Card", _MAPPING, _COLUMNS)

    staged = session.importers.read(account, data, file_name="a.csv")

    assert staged.mapping.invert is False


def test_a_saved_format_serves_another_account_at_the_same_bank(session: FamilySession) -> None:
    formats = session.importers.formats
    own = formats.save(_account(session), "Own", _MAPPING, _COLUMNS, institution="Monzo")

    staged = session.importers.read(_account(session, "current"), _DATA, file_name="b.csv")

    assert (staged.layout, staged.format_id) == ("saved", own.id)
