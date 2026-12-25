from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

import pytest
from sqlalchemy import text

import penzo
from penzo.data import DataError
from penzo.family import DuplicateFamilyError, FamilyError

if TYPE_CHECKING:
    from pathlib import Path


def test_create_returns_family_with_uuid_id_stripped_name_and_created_at(c: penzo.Client) -> None:
    family = c.family.create("  Smith  ", "password123456")
    assert isinstance(family.id, str)
    assert len(family.id) == 36  # UUID length
    assert family.name == "Smith"
    assert isinstance(family.created_at, datetime)
    assert family.deleted_at is None


def test_create_duplicate_name_raises_duplicate_family_error(c: penzo.Client) -> None:
    c.family.create("Smith", "password123456")
    with pytest.raises(DuplicateFamilyError):
        c.family.create("SMITH", "password123456")


def test_create_invalid_name_raises_family_error(c: penzo.Client) -> None:
    with pytest.raises(FamilyError):
        c.family.create("", "password123456")

    with pytest.raises(FamilyError):
        c.family.create("   ", "password123456")

    with pytest.raises(FamilyError):
        c.family.create("a" * 61, "password123456")

    with pytest.raises(FamilyError):
        c.family.create(123, "password123456")  # type: ignore[arg-type]


def test_create_invalid_password_raises_family_error(c: penzo.Client) -> None:
    with pytest.raises(FamilyError):
        c.family.create("Smith", "")

    with pytest.raises(FamilyError):
        c.family.create("Smith", "short")

    with pytest.raises(FamilyError):
        c.family.create("Smith", "a" * 1025)

    with pytest.raises(FamilyError):
        c.family.create("Smith", 123)  # type: ignore[arg-type]


def test_create_password_not_stored_in_plaintext(c: penzo.Client) -> None:
    c.family.create("Smith", "password123456")
    with c._engine.connect() as connection:
        stored = connection.execute(text("SELECT password_hash FROM family")).scalar_one()
    assert stored.startswith("scrypt$")
    assert "password123456" not in stored


def test_get_returns_family_by_id(c: penzo.Client) -> None:
    family = c.family.create("Smith", "password123456")
    retrieved = c.family.get(family.id)
    assert retrieved is not None
    assert retrieved.id == family.id
    assert retrieved.name == "Smith"

    assert c.family.get("00000000-0000-4000-8000-000000000000") is None


def test_get_invalid_id_raises_data_error(c: penzo.Client) -> None:
    with pytest.raises(DataError):
        c.family.get("not-a-uuid")


def test_verify_returns_correct_values(c: penzo.Client) -> None:
    c.family.create("Smith", "password123456")

    # Correct password
    assert c.family.verify("Smith", "password123456") is True

    # Wrong password
    assert c.family.verify("Smith", "wrong") is False

    # Unknown family
    assert c.family.verify("Unknown", "password123456") is False

    # Invalid name
    assert c.family.verify("", "password123456") is False

    # Non-str password
    assert c.family.verify("Smith", 123) is False  # type: ignore[arg-type]


def test_verify_is_case_insensitive(c: penzo.Client) -> None:
    c.family.create("Smith", "password123456")
    assert c.family.verify("smith", "password123456") is True
    assert c.family.verify("SMITH", "password123456") is True


def test_database_persists_across_clients(tmp_path: Path) -> None:
    path = tmp_path / "sub" / "p.db"
    client1 = penzo.client(path)
    family = client1.family.create("Smith", "password123456")
    client1.close()

    client2 = penzo.client(path)
    retrieved = client2.family.get(family.id)
    assert retrieved is not None
    assert retrieved.name == "Smith"
    client2.close()


def test_client_creates_missing_directories(tmp_path: Path) -> None:
    path = tmp_path / "sub" / "p.db"
    client = penzo.client(path)
    assert path.exists()
    client.close()


def test_client_context_manager_closes(c: penzo.Client) -> None:
    with c as client:
        assert client is c
    assert c._engine.pool.checkedout() == 0  # type: ignore[attr-defined]


def test_penzo_exports_client_and_client_class() -> None:
    assert hasattr(penzo, "client")
    assert hasattr(penzo, "Client")
