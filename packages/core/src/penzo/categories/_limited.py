"""The plan's limits on categories."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from penzo._shared._review import _Reviewable

if TYPE_CHECKING:
    import builtins

    from sqlalchemy.orm import Session

    from penzo.icons import IconInfo

__all__: list[str] = []


class _Limited(_Reviewable):
    """The part of ``Categories`` that keeps within the plan."""

    def custom_limit(self) -> int | None:
        """Return how many categories of its own the plan allows. None is no limit."""
        return self._family._families._category_limit("custom")

    def subcategory_limit(self) -> int | None:
        """Return how many subcategories a category may have. None is no limit."""
        return self._family._families._category_limit("subcategory")

    def icons(self) -> builtins.list[IconInfo]:
        """Return the free icons and those the add-ons add, in name order."""
        from penzo.icons import list_icons

        from ._icons import _added_icons

        every = [*list_icons(), *_added_icons(self._family).values()]
        return sorted(every, key=lambda icon: icon.name)

    def locked_icons(self) -> frozenset[str]:
        """Return the icons the plan does not let the family choose."""
        from ._icons import _added_icons

        if self._family._families._premium_designs("icons"):
            return frozenset()
        return frozenset(_added_icons(self._family))

    def _check_subcategories(
        self, session: Session, parent_id: str, locked: frozenset[str], limit: int | None
    ) -> None:
        from ._plan import _check_room

        children = [c for c in self._children(session, parent_id) if c.id not in locked]
        _check_room(len(children), limit, "subcategories in a category")

    def _children(self, session: Session, parent_id: str | None) -> builtins.list[Any]:
        from sqlalchemy import select

        table = self._table()
        query = select(table).where(table.parent_id == parent_id, table.deleted_at.is_(None))
        return list(session.scalars(query))
