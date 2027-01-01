from __future__ import annotations

from datetime import date, timedelta
from typing import TYPE_CHECKING

import pytest
from sqlalchemy import text

import penzo
from penzo.data import _helpers
from penzo.families import (
    FamilyError,
    FamilyLoggedOutError,
    InvalidCredentialsError,
    TooManyAttemptsError,
)

if TYPE_CHECKING:
    from pathlib import Path

PASSWORD = "password123456"  # noqa: S105 - test value
NEW_PASSWORD = "another-password-1"  # noqa: S105 - test value


def test_family_database_is_encrypted_and_holds_no_plaintext(c: penzo.Client, folder: Path) -> None:
    created = c.families.create("Smith", PASSWORD, "Admin", date(1990, 1, 1))
    with c.families.login("Smith", PASSWORD) as session, session._sessions().begin() as db:
        db.execute(text("INSERT INTO meta VALUES ('probe', 'SECRET-MARKER')"))

    raw = (folder / "families" / f"{created.family.id}.db").read_bytes()
    assert not raw.startswith(b"SQLite format")
    assert b"SECRET-MARKER" not in raw
    assert PASSWORD.encode() not in (folder / "penzo.db").read_bytes()


def test_data_persists_and_reads_back_after_reopening(folder: Path) -> None:
    with penzo.client(folder) as first:
        first.families.create("Smith", PASSWORD, "Admin", date(1990, 1, 1))
        session = first.families.login("Smith", PASSWORD)
        with session._sessions().begin() as db:
            db.execute(text("INSERT INTO meta VALUES ('probe', 'kept')"))
    assert session.logged_out

    with penzo.client(folder) as second:
        session = second.families.login("smith", PASSWORD)
        with session._sessions()() as db:
            assert (
                db.execute(text("SELECT value FROM meta WHERE key='probe'")).scalar_one() == "kept"
            )


@pytest.mark.parametrize(
    ("name", "password"), [("Smith", "wrong"), ("Nobody", PASSWORD), ("", "x")]
)
def test_wrong_name_or_password_gives_the_same_error(
    c: penzo.Client, name: str, password: str
) -> None:
    c.families.create("Smith", PASSWORD, "Admin", date(1990, 1, 1))
    with pytest.raises(InvalidCredentialsError, match="Wrong family name or password"):
        c.families.login(name, password)


def test_logout_wipes_the_key_and_stops_access(c: penzo.Client) -> None:
    c.families.create("Smith", PASSWORD, "Admin", date(1990, 1, 1))
    session = c.families.login("Smith", PASSWORD)
    assert session.read_only is False
    key = session._data_key
    session.logout()
    session.logout()

    assert session.logged_out
    assert not key
    with pytest.raises(FamilyLoggedOutError):
        session._sessions()


def test_change_password_keeps_data_and_recovery_key(c: penzo.Client) -> None:
    created = c.families.create("Smith", PASSWORD, "Admin", date(1990, 1, 1))
    with c.families.login("Smith", PASSWORD) as session:
        with pytest.raises(InvalidCredentialsError):
            session.change_password("wrong", NEW_PASSWORD)
        with pytest.raises(FamilyError):
            session.change_password(PASSWORD, "short")
        session.change_password(PASSWORD, NEW_PASSWORD)

    with pytest.raises(InvalidCredentialsError):
        c.families.login("Smith", PASSWORD)
    c.families.login("Smith", NEW_PASSWORD).logout()
    assert c.families.check_recovery_key("Smith", created.recovery_key)


def test_recover_sets_a_new_password(c: penzo.Client) -> None:
    created = c.families.create("Smith", PASSWORD, "Admin", date(1990, 1, 1))
    typed = created.recovery_key.lower().replace("-", " ")

    with pytest.raises(InvalidCredentialsError):
        c.families.recover("Smith", "not-a-key", NEW_PASSWORD)
    c.families.recover("Smith", typed, NEW_PASSWORD)

    c.families.login("Smith", NEW_PASSWORD).logout()
    with pytest.raises(InvalidCredentialsError):
        c.families.login("Smith", PASSWORD)


def test_new_recovery_key_replaces_the_old_one(c: penzo.Client) -> None:
    created = c.families.create("Smith", PASSWORD, "Admin", date(1990, 1, 1))
    with c.families.login("Smith", PASSWORD) as session:
        replacement = session.new_recovery_key(PASSWORD)

    assert c.families.check_recovery_key("Smith", created.recovery_key) is False
    assert c.families.check_recovery_key("Smith", replacement) is True


def test_recovery_key_is_not_shown_in_repr(c: penzo.Client) -> None:
    created = c.families.create("Smith", PASSWORD, "Admin", date(1990, 1, 1))
    assert created.recovery_key not in repr(created)


def test_repeated_wrong_attempts_lock_out_until_the_delay_passes(
    folder: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    with penzo.client(folder) as first:
        first.families.create("Smith", PASSWORD, "Admin", date(1990, 1, 1))
        for _ in range(5):
            with pytest.raises(InvalidCredentialsError):
                first.families.login("Smith", "wrong")

    with penzo.client(folder) as second:
        with pytest.raises(TooManyAttemptsError) as locked:
            second.families.login("Smith", PASSWORD)
        assert 0 < locked.value.retry_after <= 30

        later = _helpers.utc_now() + timedelta(minutes=1)
        monkeypatch.setattr("penzo.data._helpers.utc_now", lambda: later)
        second.families.login("Smith", PASSWORD).logout()
        with pytest.raises(InvalidCredentialsError):
            second.families.login("Smith", "wrong")


def test_unsafe_stored_settings_are_refused(c: penzo.Client) -> None:
    c.families.create("Smith", PASSWORD, "Admin", date(1990, 1, 1))
    with c._engine.begin() as connection:
        connection.execute(text("UPDATE family SET kdf_memory_kib = 2000000000"))
    with pytest.raises(InvalidCredentialsError):
        c.families.login("Smith", PASSWORD)


def test_missing_data_file_is_an_error_not_a_new_empty_family(
    c: penzo.Client, folder: Path
) -> None:
    created = c.families.create("Smith", PASSWORD, "Admin", date(1990, 1, 1))
    path = folder / "families" / f"{created.family.id}.db"
    path.unlink()

    with pytest.raises(FileNotFoundError):
        c.families.login("Smith", PASSWORD)
    assert not path.exists()


def test_failed_create_leaves_no_row_or_file(
    c: penzo.Client, folder: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def _fail(*_args: object) -> None:
        raise OSError("disk full")

    monkeypatch.setattr("penzo._db._vault._upgrade", _fail, raising=False)
    monkeypatch.setattr("penzo._db._migrate._upgrade", _fail)
    with pytest.raises(OSError, match="disk full"):
        c.families.create("Smith", PASSWORD, "Admin", date(1990, 1, 1))

    assert c.families.list() == []
    assert list((folder / "families").glob("*")) == []
