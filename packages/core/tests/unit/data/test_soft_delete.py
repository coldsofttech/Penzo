from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta, timezone
from typing import TYPE_CHECKING

import pytest

from penzo.data import DataError
from penzo.data._helpers import (
    active,
    delete_cascade,
    is_deleted,
    mark_deleted,
    restore,
    restore_cascade,
)

if TYPE_CHECKING:
    pass


@dataclass(frozen=True)
class Row:
    id: int
    deleted_at: datetime | None = None


def test_is_deleted() -> None:
    row = Row(id=1, deleted_at=None)
    assert not is_deleted(row)

    row_deleted = Row(id=1, deleted_at=datetime(2023, 1, 1))
    assert is_deleted(row_deleted)


def test_mark_deleted_default() -> None:
    row = Row(id=1)
    result = mark_deleted(row)
    assert result.deleted_at is not None
    assert result.deleted_at.tzinfo is not None


def test_mark_deleted_explicit_at() -> None:
    row = Row(id=1)
    at = datetime(2023, 1, 1, 12, 0, 0, tzinfo=timezone(timedelta(hours=2)))
    result = mark_deleted(row, at=at)
    assert result.deleted_at == at
    assert result.deleted_at.utcoffset() == timedelta(0)


def test_mark_deleted_naive_at_raises() -> None:
    row = Row(id=1)
    with pytest.raises(DataError):
        mark_deleted(row, at=datetime(2023, 1, 1))


def test_mark_deleted_idempotent() -> None:
    row = Row(id=1)
    result1 = mark_deleted(row, at=datetime(2023, 1, 1, tzinfo=UTC))
    result2 = mark_deleted(result1, at=datetime(2023, 1, 2, tzinfo=UTC))
    assert result1.deleted_at == result2.deleted_at


def test_restore() -> None:
    row = Row(id=1, deleted_at=datetime(2023, 1, 1))
    result = restore(row)
    assert result.deleted_at is None


def test_active_default() -> None:
    rows = [Row(id=1), Row(id=2, deleted_at=datetime(2023, 1, 1))]
    result = active(rows)
    assert len(result) == 1
    assert result[0].id == 1


def test_active_include_deleted() -> None:
    rows = [Row(id=1), Row(id=2, deleted_at=datetime(2023, 1, 1))]
    result = active(rows, include_deleted=True)
    assert len(result) == 2


def test_delete_cascade() -> None:
    parent = Row(id=1)
    children = [Row(id=2), Row(id=3, deleted_at=datetime(2023, 1, 1))]
    parent_result, children_result = delete_cascade(parent, children)

    assert parent_result.deleted_at is not None
    assert children_result[0].deleted_at == parent_result.deleted_at
    assert children_result[1].deleted_at == datetime(2023, 1, 1)


def test_restore_cascade() -> None:
    parent = Row(id=1, deleted_at=datetime(2023, 1, 1))
    children = [
        Row(id=2, deleted_at=datetime(2023, 1, 1)),
        Row(id=3, deleted_at=datetime(2023, 1, 2)),
    ]
    parent_result, children_result = restore_cascade(parent, children)

    assert parent_result.deleted_at is None
    assert children_result[0].deleted_at is None
    assert children_result[1].deleted_at == datetime(2023, 1, 2)


def test_check_non_dataclass_raises() -> None:
    class NotDataclass:
        pass

    with pytest.raises(DataError):
        is_deleted(NotDataclass())


def test_delete_cascade_on_deleted_parent_can_be_restored() -> None:
    parent = Row(id=1, deleted_at=datetime(2023, 1, 1))
    parent, children = delete_cascade(parent, [Row(id=2)])

    _, restored = restore_cascade(parent, children)

    assert restored[0].deleted_at is None
