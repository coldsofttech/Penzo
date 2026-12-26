from __future__ import annotations

import uuid
from datetime import date

import pytest

import penzo
from penzo.family import DuplicateFamilyError, FamilyError, FamilyLimitError


@pytest.fixture
def pro(monkeypatch: pytest.MonkeyPatch) -> list[int | None]:
    holder: list[int | None] = [None]

    def _load_addons(_host: object) -> list[object]:
        class MockAddon:
            def family_limit(self) -> int | None:
                return holder[0]

        return [MockAddon()]

    monkeypatch.setattr("penzo.addons._discover._load_addons", _load_addons)
    return holder


def test_first_family_is_primary(c: penzo.Client) -> None:
    family = c.family.create("Smith", "password123456", "Admin", date(1990, 1, 1)).family
    assert family.is_primary is True


def test_second_family_raises_family_limit_error(c: penzo.Client) -> None:
    c.family.create("Smith", "password123456", "Admin", date(1990, 1, 1))
    with pytest.raises(FamilyLimitError):
        c.family.create("Jones", "password123456", "Admin", date(1990, 1, 1))
    assert len(c.family.list()) == 1


def test_duplicate_name_raises_duplicate_family_error_not_limit(c: penzo.Client) -> None:
    c.family.create("Smith", "password123456", "Admin", date(1990, 1, 1))
    with pytest.raises(DuplicateFamilyError):
        c.family.create("SMITH", "password123456", "Admin", date(1990, 1, 1))


def test_pro_limit_3_creates_three_families_then_raises_limit_error(
    pro: list[int | None], c: penzo.Client
) -> None:
    pro[0] = 3
    f1 = c.family.create("Smith", "password123456", "Admin", date(1990, 1, 1)).family
    f2 = c.family.create("Jones", "password123456", "Admin", date(1990, 1, 1)).family
    f3 = c.family.create("Williams", "password123456", "Admin", date(1990, 1, 1)).family
    assert f1.is_primary is True
    assert f2.is_primary is False
    assert f3.is_primary is False

    with pytest.raises(FamilyLimitError):
        c.family.create("Brown", "password123456", "Admin", date(1990, 1, 1))

    families = c.family.list()
    assert len(families) == 3
    assert families[0].name == "Smith"
    assert families[1].name == "Jones"
    assert families[2].name == "Williams"


def test_list_returns_families_oldest_first(pro: list[int | None], c: penzo.Client) -> None:
    pro[0] = 3
    c.family.create("Smith", "password123456", "Admin", date(1990, 1, 1))
    c.family.create("Jones", "password123456", "Admin", date(1990, 1, 1))
    c.family.create("Williams", "password123456", "Admin", date(1990, 1, 1))

    families = c.family.list()
    assert [f.name for f in families] == ["Smith", "Jones", "Williams"]


def test_set_primary_makes_second_primary_and_first_not(
    pro: list[int | None], c: penzo.Client
) -> None:
    pro[0] = 3
    c.family.create("Smith", "password123456", "Admin", date(1990, 1, 1))
    f2 = c.family.create("Jones", "password123456", "Admin", date(1990, 1, 1)).family

    c.family.set_primary(f2.id)
    primary = {f.name: f.is_primary for f in c.family.list()}
    assert primary == {"Smith": False, "Jones": True}


def test_set_primary_with_unknown_uuid_raises_family_error(c: penzo.Client) -> None:
    with pytest.raises(FamilyError):
        c.family.set_primary(str(uuid.uuid4()))


def test_downgrade_limit(pro: list[int | None], c: penzo.Client) -> None:
    pro[0] = 3
    f1 = c.family.create("Smith", "password123456", "Admin", date(1990, 1, 1)).family
    f2 = c.family.create("Jones", "password123456", "Admin", date(1990, 1, 1)).family
    f3 = c.family.create("Williams", "password123456", "Admin", date(1990, 1, 1)).family

    pro[0] = 1
    assert c.family.is_read_only(f1.id) is False
    assert c.family.is_read_only(f2.id) is True
    assert c.family.is_read_only(f3.id) is True

    c.family.set_primary(f3.id)
    assert c.family.is_read_only(f3.id) is False
    assert c.family.is_read_only(f1.id) is True


def test_limit_none_all_families_writable(pro: list[int | None], c: penzo.Client) -> None:
    pro[0] = None
    f1 = c.family.create("Smith", "password123456", "Admin", date(1990, 1, 1)).family
    f2 = c.family.create("Jones", "password123456", "Admin", date(1990, 1, 1)).family
    assert c.family.is_read_only(f1.id) is False
    assert c.family.is_read_only(f2.id) is False


def test_is_read_only_unknown_uuid_raises_family_error(c: penzo.Client) -> None:
    with pytest.raises(FamilyError):
        c.family.is_read_only(str(uuid.uuid4()))


def test_can_create_says_when_the_family_limit_is_reached(c: penzo.Client) -> None:
    assert c.family.can_create()
    c.family.create("Smith", "password123456", "Admin", date(1990, 1, 1))
    assert not c.family.can_create()
