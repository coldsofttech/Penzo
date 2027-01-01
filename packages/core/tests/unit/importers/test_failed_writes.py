"""An import, undo or delete that fails part way changes nothing (PZ-NFR-REL-01)."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from penzo.accounts import Account
    from penzo.families import FamilySession
    from penzo.importers import StagedImport

_CSV = b"Date,Description,Amount\n02/02/2026,Coffee,-3.50\n13/02/2026,Salary,1200.00\n"
_REMOVING = "penzo.transactions._editing._removing"


class _Boom(RuntimeError):
    """An error nothing expects."""


def _fail(*_args: object, **_kwargs: object) -> None:
    raise _Boom


def _state(session: FamilySession, folder: Path) -> tuple[Any, ...]:
    """Every transaction, line and statement row, and every statement file."""
    from sqlalchemy import select

    from penzo._db._vault_migrations._tables._ledger_tables import (
        _StatementRow,
        _TxnLineRow,
        _TxnRow,
    )

    with session._sessions()() as vault:
        tables = tuple(
            vault.execute(select(row.__table__).order_by(row.__table__.c.id)).all()
            for row in (_TxnRow, _TxnLineRow, _StatementRow)
        )
    kept = folder / "statements" / str(session.family.id)
    return (*tables, sorted(path.name for path in kept.iterdir()) if kept.is_dir() else [])


def _staged(session: FamilySession, account: Account) -> StagedImport:
    return session.importers.read(account.id, _CSV, file_name="feb.csv")


def _fail_after_first_row(done: int, _total: int) -> None:
    if done >= 1:
        raise _Boom


@pytest.mark.parametrize("step", ["first row saved", "last step"])
def test_a_failed_import_changes_nothing(
    session: FamilySession,
    account: Account,
    folder: Path,
    monkeypatch: pytest.MonkeyPatch,
    step: str,
) -> None:
    staged = _staged(session, account)
    before = _state(session, folder)
    progress: Callable[[int, int], None] | None = None
    if step == "last step":
        monkeypatch.setattr("penzo._engine._file_recurring", _fail)
    else:
        progress = _fail_after_first_row

    with pytest.raises(_Boom):
        session.importers.commit(staged, progress=progress)

    assert _state(session, folder) == before


def test_an_import_cancelled_part_way_changes_nothing(
    session: FamilySession, account: Account, folder: Path
) -> None:
    from penzo.importers import ImportCancelledError

    staged = _staged(session, account)
    before = _state(session, folder)
    asked: list[bool] = []

    def _cancelled() -> bool:
        asked.append(True)
        return len(asked) > 1

    with pytest.raises(ImportCancelledError):
        session.importers.commit(staged, cancelled=_cancelled)

    assert len(asked) == 2
    assert _state(session, folder) == before


@pytest.mark.parametrize("action", ["undo_import", "delete"])
def test_a_failed_removal_changes_nothing(
    session: FamilySession,
    account: Account,
    folder: Path,
    monkeypatch: pytest.MonkeyPatch,
    action: str,
) -> None:
    saved = session.importers.commit(_staged(session, account))
    before = _state(session, folder)
    # Fails after the rows are removed, just before the change is saved.
    monkeypatch.setattr(f"{_REMOVING}._retire_if_empty", _fail)

    with pytest.raises(_Boom):
        getattr(session.transactions, action)(saved.transaction_id)

    assert _state(session, folder) == before


def test_an_undo_that_fails_between_rows_changes_nothing(
    session: FamilySession,
    account: Account,
    folder: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from penzo.transactions._editing import _removing

    saved = session.importers.commit(_staged(session, account))
    before = _state(session, folder)
    assert saved.transaction_id is not None
    transaction_id, remove = saved.transaction_id, _removing._remove
    removed: list[object] = []

    def _remove_one(*args: Any) -> None:
        if removed:
            raise _Boom
        removed.append(remove(*args))

    monkeypatch.setattr(_removing, "_remove", _remove_one)

    with pytest.raises(_Boom):
        session.transactions.undo_import(transaction_id)

    assert removed
    assert _state(session, folder) == before
