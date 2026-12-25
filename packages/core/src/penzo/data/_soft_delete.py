from __future__ import annotations

from typing import TYPE_CHECKING, TypeVar

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import datetime

_T = TypeVar("_T")


def is_deleted(item: object) -> bool:
    """Check whether a record is soft-deleted.

    Args:
        item: A dataclass instance with a ``deleted_at`` field.

    Returns:
        True when ``deleted_at`` is set.

    Raises:
        DataError: If the item is not a dataclass instance with ``deleted_at``.
    """
    _check(item)
    return item.deleted_at is not None  # type: ignore[attr-defined]


def mark_deleted(item: _T, at: datetime | None = None) -> _T:
    """Return a soft-deleted copy of a record.

    Args:
        item: The record to delete.
        at: Deletion time; defaults to now. Must be timezone-aware.

    Returns:
        A copy with ``deleted_at`` set in UTC, or the item itself if already deleted.

    Raises:
        DataError: If the item or timestamp is invalid.
    """
    from dataclasses import replace

    from ._time import to_utc, utc_now

    if is_deleted(item):
        return item
    return replace(item, deleted_at=utc_now() if at is None else to_utc(at))  # type: ignore[type-var]


def restore(item: _T) -> _T:
    """Return an active copy of a record.

    Args:
        item: The record to restore.

    Returns:
        A copy with ``deleted_at`` cleared, or the item itself if already active.

    Raises:
        DataError: If the item is invalid.
    """
    from dataclasses import replace

    if not is_deleted(item):
        return item
    return replace(item, deleted_at=None)  # type: ignore[type-var]


def active(items: Iterable[_T], include_deleted: bool = False) -> list[_T]:
    """Hide soft-deleted records unless asked to include them.

    Args:
        items: The records to filter.
        include_deleted: Return deleted records as well.

    Returns:
        The matching records as a list.

    Raises:
        DataError: If an item is invalid.
    """
    if include_deleted:
        return list(items)
    return [item for item in items if not is_deleted(item)]


def delete_cascade(
    parent: _T, children: Iterable[_T], at: datetime | None = None
) -> tuple[_T, list[_T]]:
    """Soft-delete a parent and its children with one shared timestamp.

    Args:
        parent: The parent record, such as a batch.
        children: Its child records, such as statements or transactions.
        at: Deletion time; defaults to now. An already-deleted parent keeps its own time.

    Returns:
        The deleted parent and children. Children already deleted keep their timestamp.

    Raises:
        DataError: If an item or the timestamp is invalid.
    """
    from dataclasses import replace

    deleted_parent = mark_deleted(parent, at)
    stamp = deleted_parent.deleted_at  # type: ignore[attr-defined]
    return deleted_parent, [
        child if is_deleted(child) else replace(child, deleted_at=stamp)  # type: ignore[type-var]
        for child in children
    ]


def restore_cascade(parent: _T, children: Iterable[_T]) -> tuple[_T, list[_T]]:
    """Restore a parent and the children deleted together with it.

    Args:
        parent: The parent record.
        children: Its child records.

    Returns:
        The restored parent and children. Children deleted at a different time stay deleted.

    Raises:
        DataError: If an item is invalid.
    """
    kids = list(children)
    if not is_deleted(parent):
        return parent, kids
    stamp = parent.deleted_at  # type: ignore[attr-defined]
    return restore(parent), [
        restore(c) if is_deleted(c) and c.deleted_at == stamp else c  # type: ignore[attr-defined]
        for c in kids
    ]


def _check(item: object) -> None:
    from dataclasses import is_dataclass

    from ._errors import DataError

    if isinstance(item, type) or not is_dataclass(item) or not hasattr(item, "deleted_at"):
        raise DataError("Item must be a dataclass instance with a 'deleted_at' field.")


__all__ = [
    "active",
    "delete_cascade",
    "is_deleted",
    "mark_deleted",
    "restore",
    "restore_cascade",
]
