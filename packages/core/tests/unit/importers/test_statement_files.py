"""Keeping an encrypted copy of each imported statement, and exporting the originals."""

from __future__ import annotations

import io
import json
import zipfile
from dataclasses import replace
from datetime import date
from typing import TYPE_CHECKING

import pytest

from penzo.exports import full_export
from penzo.importers import ImportCancelledError, StatementError

if TYPE_CHECKING:
    from pathlib import Path

    from penzo.accounts import Account
    from penzo.families import FamilySession
    from penzo.importers import ImportSummary

_CSV = b"Date,Description,Amount\n02/02/2026,Coffee,-3.50\n13/02/2026,Salary,1200.00\n"


def _account(session: FamilySession, name: str = "Main", kind: str = "current") -> Account:
    return session.accounts.create(name, kind, "GBP", institution="Monzo", country="GB")


def _import(session: FamilySession, account: Account, name: str = "feb.csv") -> ImportSummary:
    return session.importers.commit(session.importers.read(account.id, _CSV, file_name=name))


def _kept(folder: Path, session: FamilySession) -> list[Path]:
    path = folder / "statements" / str(session.family.id)
    return sorted(path.iterdir()) if path.is_dir() else []


def _export(session: FamilySession) -> zipfile.ZipFile:
    return zipfile.ZipFile(io.BytesIO(full_export(session, "json").content))


def test_the_file_is_kept_encrypted(session: FamilySession, folder: Path) -> None:
    _import(session, _account(session))

    (stored,) = _kept(folder, session)
    assert b"Coffee" not in stored.read_bytes()


def test_the_same_file_is_kept_once_until_no_account_uses_it(
    session: FamilySession, folder: Path
) -> None:
    first, second = _account(session), _account(session, "Other", "savings")
    _import(session, first)
    _import(session, second)
    assert len(_kept(folder, session)) == 1

    session.accounts.delete(first.id)
    assert len(_kept(folder, session)) == 1
    session.accounts.delete(second.id)
    assert _kept(folder, session) == []


def test_a_cancelled_import_leaves_no_file(session: FamilySession, folder: Path) -> None:
    staged = session.importers.read(_account(session).id, _CSV, file_name="feb.csv")

    with pytest.raises(ImportCancelledError):
        session.importers.commit(staged, cancelled=lambda: True)

    assert _kept(folder, session) == []


def test_a_different_file_is_refused(session: FamilySession, folder: Path) -> None:
    staged = session.importers.read(_account(session).id, _CSV, file_name="feb.csv")

    with pytest.raises(StatementError, match="not the one"):
        session.importers.commit(replace(staged, content=b"something else"))

    assert _kept(folder, session) == []


def test_export_holds_the_original_and_its_links(session: FamilySession) -> None:
    _import(session, _account(session, "../Joint: bills"), "CON.csv")
    session.transactions.add(_account(session, "Rainy day", "savings").id, date(2026, 1, 1), -100)

    with _export(session) as archive:
        (listed,) = json.loads(archive.read("statement_files.json"))
        transactions = json.loads(archive.read("transactions.json"))
        original = archive.read(listed["file"])

    assert original == _CSV
    assert listed["file"] == "statements/_Joint_ bills/2026-02-02 to 2026-02-13 _CON.csv"
    assert (listed["original_file_name"], listed["transactions"]) == ("CON.csv", 2)
    assert sorted(each["statement_file"] for each in transactions) == ["", *[listed["file"]] * 2]


def test_export_says_when_a_file_is_damaged(session: FamilySession, folder: Path) -> None:
    _import(session, _account(session))
    (stored,) = _kept(folder, session)
    stored.write_bytes(stored.read_bytes()[:-1])

    with _export(session) as archive:
        (listed,) = json.loads(archive.read("statement_files.json"))
        assert not [name for name in archive.namelist() if name.startswith("statements/")]

    assert listed["file"] == ""
