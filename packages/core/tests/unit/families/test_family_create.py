from __future__ import annotations

from datetime import date, datetime
from typing import TYPE_CHECKING

import pytest

import penzo
from penzo.data import DataError
from penzo.families import DuplicateFamilyError, FamilyError

if TYPE_CHECKING:
    from pathlib import Path


def test_create_returns_family_with_uuid_id_stripped_name_and_created_at(c: penzo.Client) -> None:
    family = c.families.create("  Smith  ", "password123456", "Admin", date(1990, 1, 1)).family
    assert isinstance(family.id, str)
    assert len(family.id) == 36  # UUID length
    assert family.name == "Smith"
    assert isinstance(family.created_at, datetime)
    assert family.deleted_at is None


def test_create_duplicate_name_raises_duplicate_family_error(c: penzo.Client) -> None:
    c.families.create("Smith", "password123456", "Admin", date(1990, 1, 1))
    with pytest.raises(DuplicateFamilyError):
        c.families.create("SMITH", "password123456", "Admin", date(1990, 1, 1))


def test_create_invalid_name_raises_family_error(c: penzo.Client) -> None:
    with pytest.raises(FamilyError):
        c.families.create("", "password123456", "Admin", date(1990, 1, 1))

    with pytest.raises(FamilyError):
        c.families.create("   ", "password123456", "Admin", date(1990, 1, 1))

    with pytest.raises(FamilyError):
        c.families.create("a" * 61, "password123456", "Admin", date(1990, 1, 1))

    with pytest.raises(FamilyError):
        c.families.create(123, "password123456", "Admin", date(1990, 1, 1))  # type: ignore[arg-type]


def test_create_invalid_password_raises_family_error(c: penzo.Client) -> None:
    with pytest.raises(FamilyError):
        c.families.create("Smith", "", "Admin", date(1990, 1, 1))

    with pytest.raises(FamilyError):
        c.families.create("Smith", "short", "Admin", date(1990, 1, 1))

    with pytest.raises(FamilyError):
        c.families.create("Smith", "a" * 61, "Admin", date(1990, 1, 1))

    with pytest.raises(FamilyError):
        c.families.create("Smith", 123, "Admin", date(1990, 1, 1))  # type: ignore[arg-type]


def test_get_returns_family_by_id(c: penzo.Client) -> None:
    family = c.families.create("Smith", "password123456", "Admin", date(1990, 1, 1)).family
    retrieved = c.families.get(family.id)
    assert retrieved is not None
    assert retrieved.id == family.id
    assert retrieved.name == "Smith"

    assert c.families.get("00000000-0000-4000-8000-000000000000") is None


def test_get_invalid_id_raises_data_error(c: penzo.Client) -> None:
    with pytest.raises(DataError):
        c.families.get("not-a-uuid")


def test_database_persists_across_clients(tmp_path: Path) -> None:
    path = tmp_path / "data"
    client1 = penzo.client(path)
    family = client1.families.create("Smith", "password123456", "Admin", date(1990, 1, 1)).family
    client1.close()

    client2 = penzo.client(path)
    retrieved = client2.families.get(family.id)
    assert retrieved is not None
    assert retrieved.name == "Smith"
    client2.close()


def test_client_creates_missing_directories(tmp_path: Path) -> None:
    path = tmp_path / "data"
    client = penzo.client(path)
    assert (path / "penzo.db").exists()
    client.close()


def test_client_context_manager_closes(c: penzo.Client) -> None:
    with c as client:
        assert client is c
    assert c._engine.pool.checkedout() == 0  # type: ignore[attr-defined]


def test_penzo_exports_client_and_client_class() -> None:
    assert hasattr(penzo, "client")
    assert hasattr(penzo, "Client")


@pytest.mark.parametrize("length", [12, 60])
def test_create_accepts_the_password_length_limits(c: penzo.Client, length: int) -> None:
    c.families.create("Smith", "a" * length, "Admin", date(1990, 1, 1))
    c.families.login("Smith", "a" * length).logout()
