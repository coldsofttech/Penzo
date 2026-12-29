"""Saved statement formats: saving, sharing and who may change them."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from penzo.importers import ColumnMapping, StatementError

if TYPE_CHECKING:
    import penzo
    from penzo.families import FamilySession

_COLUMNS = ["Date", "Description", "Amount"]
_MAPPING = ColumnMapping("Date", "Description", amount="Amount", date_format="%d/%m/%Y")
_OWN = "their own password"


def _account(session: FamilySession) -> str:
    return session.accounts.create("Main", "savings", "GBP", institution="Monzo", country="GB").id


def test_saving_again_replaces_and_deleting_removes(session: FamilySession) -> None:
    account = _account(session)
    formats = session.importers.formats

    first = formats.save(account, " Monzo  CSV ", _MAPPING, _COLUMNS)
    again = formats.save(account, "monzo csv", _MAPPING, _COLUMNS)

    assert (first.name, again.id, again.mapping.date_format) == ("Monzo CSV", first.id, None)
    assert [(f.name, f.file_type) for f in formats.list(account)] == [("monzo csv", "csv")]
    formats.delete(first.id)
    assert formats.list(account) == []


@pytest.mark.parametrize(("name", "columns"), [(" ", _COLUMNS), ("CSV", ["Date"])])
def test_a_bad_format_is_refused(session: FamilySession, name: str, columns: list[str]) -> None:
    with pytest.raises(StatementError):
        session.importers.formats.save(_account(session), name, _MAPPING, columns)


def test_a_junior_uses_but_never_creates(c: penzo.Client, session: FamilySession) -> None:
    saved = session.importers.formats.save(_account(session), "Shared", _MAPPING, _COLUMNS)
    born = date(date.today().year - 10, 1, 1)
    junior = session.profiles.create("Kid", "junior", date_of_birth=born).id
    temporary = session.profiles.reset_password(junior)

    with c.families.login("Smith", temporary, junior) as theirs:
        theirs.change_password(temporary, _OWN)
        account = _account(theirs)
        formats = theirs.importers.formats

        assert [(f.name, f.editable) for f in formats.list(account)] == [("Shared", False)]
        assert not formats.can_save()
        with pytest.raises(StatementError, match="junior"):
            formats.save(account, "Mine", _MAPPING, _COLUMNS)
        with pytest.raises(StatementError, match="creator"):
            formats.delete(saved.id)


def test_formats_follow_bank_and_type_and_a_renamed_bank(session: FamilySession) -> None:
    bank = session.institutions.create("Pig Bank", "bank", country="GB")
    current = session.accounts.create("Now", "current", "GBP", institution="Pig Bank", country="GB")
    savings = session.accounts.create("Pot", "savings", "GBP", institution="Pig Bank", country="GB")
    formats = session.importers.formats
    scope = {"institution": "Pig Bank", "account_type": "current"}
    formats.save(current.id, "Current", _MAPPING, _COLUMNS, **scope)
    formats.save(current.id, "Any", _MAPPING, _COLUMNS)
    with pytest.raises(StatementError, match="account type"):
        formats.save(current.id, "Bad", _MAPPING, _COLUMNS, account_type="nope")

    assert [f.name for f in formats.list(current.id)] == ["Any", "Current"]
    assert [f.name for f in formats.list(savings.id)] == ["Any"]
    assert bank.id
    session.institutions.update(bank.id, name="Hog Bank")
    assert [(f.name, f.institution) for f in formats.all()] == [
        ("Any", None),
        ("Current", "Hog Bank"),
    ]
    assert formats.rename(formats.all()[0].id, "Generic").name == "Generic"
