"""The categories a family uses."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from ._plans._limited import _Limited
from ._rows._info import _check_icon, _to_info

if TYPE_CHECKING:
    import builtins

    from sqlalchemy.orm import Session

    from ._model import CategoryInfo
    from ._type_enum import CategoryType

__all__ = ["Categories"]


class Categories(_Limited):
    """Categories and subcategories. Get it from ``FamilySession.categories``.

    What the admin adds is for the whole family. What another profile adds is its own
    until the admin approves it.
    """

    _label = "Category"

    @staticmethod
    def _table() -> Any:
        from penzo._db._vault_migrations._tables._category_tables import _CategoryRow

        return _CategoryRow

    def list(self) -> builtins.list[CategoryInfo]:
        """Return the categories and subcategories the signed-in profile can use."""
        from ._plans._plan import _hidden, _switched_off, _sync_plan

        locked = _sync_plan(self._family)
        with self._family._sessions()() as session:
            rows = self._rows(session)
            hidden = _hidden(session, rows, locked) | _switched_off(self._family)
        rows = [row for row in rows if row.id not in hidden]
        rows.sort(key=lambda row: (row.position, row.name.casefold()))
        return [self._to_info(row) for row in rows]

    def create(
        self,
        name: str,
        *,
        parent_id: str | None = None,
        type: CategoryType | str = "spend",
        icon: str = "tag",
    ) -> CategoryInfo:
        """Add a category, or a subcategory of ``parent_id``, which gives it its type.

        Raises:
            CategoryError: If a detail is not allowed.
            DuplicateCategoryError: If the name is already in use beside it.
            CategoryLimitError: If the plan allows no more, or not that icon.
        """
        from penzo._shared._names import _check_unused, _clean
        from penzo.categories._errors import CategoryError

        from ._plans._plan import _check_room, _check_unlocked, _sync_plan
        from ._type_enum import CategoryType

        clean, icon = (
            _clean(name, self._label),
            _check_icon(icon, self._family, self.locked_icons()),
        )
        locked = _sync_plan(self._family)
        custom, subs = self.custom_limit(), self.subcategory_limit()
        with self._write() as session:
            if parent_id is None:
                try:
                    kind = CategoryType(str(type)).value
                except ValueError:
                    allowed = ", ".join(each.value for each in CategoryType)
                    raise CategoryError(f"Type must be one of: {allowed}.") from None
            else:
                parent = self._row(session, parent_id)
                if parent.parent_id is not None:
                    raise CategoryError("A subcategory cannot have subcategories.")
                _check_unlocked(parent, locked)
                parent_id, kind = parent.id, parent.type
            _check_unused(clean, self._siblings(session, parent_id), self._label)
            row = self._new(name=clean, type=kind, parent_id=parent_id, icon=icon)
            session.add(row)
            session.flush()
            if parent_id is None:
                own = [r for r in self._children(session, None) if r.key is None]
                _check_room(len(own), custom, "categories of your own")
            else:
                self._check_subcategories(session, parent_id, locked, subs)
        return self._to_info(row)

    def rename(self, category_id: str, name: str, *, icon: str | None = None) -> CategoryInfo:
        """Rename a category, and change its icon if ``icon`` is given.

        Only the admin may change one the family shares. Shipped ones cannot be changed.

        Raises:
            CategoryError: If it is a shipped one.
        """
        from penzo._shared._names import _check_unused, _clean

        clean = _clean(name, self._label)
        with self._write() as session:
            row = self._unlocked(session, category_id)
            siblings = self._siblings(session, row.parent_id)
            _check_unused(clean, siblings, self._label, excluding=row.id)
            row.name = clean
            if icon is not None and icon != row.icon:
                row.icon = _check_icon(icon, self._family, self.locked_icons())
        return self._to_info(row)

    def delete(self, category_id: str) -> None:
        """Remove a category, its subcategories and the rules that choose them.

        Raises:
            CategoryError: If it is a shipped one.
        """
        from penzo._db._vault_migrations._tables._category_tables import _MerchantRow, _RuleRow
        from penzo.data import utc_now

        from ._rows._lines import _linked, _move_lines
        from ._rows._seed import _key_id

        with self._write() as session:
            row = self._unlocked(session, category_id)
            gone = [row, *(each for each in self._rows(session) if each.parent_id == row.id)]
            ids = {each.id for each in gone}
            now = utc_now()
            for each in gone:
                each.deleted_at = now
            for rule in _linked(session, _RuleRow, ids):
                rule.deleted_at = now
            for merchant in _linked(session, _MerchantRow, ids):
                merchant.category_id = None
            _move_lines(session, ids, _key_id("other.uncategorised"))

    def _unlocked(self, session: Session, category_id: str) -> Any:
        """Return a category the profile may rename or remove."""
        from penzo.categories._errors import CategoryError

        row = self._changeable(session, category_id)
        if row.key is not None:
            raise CategoryError(f"{row.name} cannot be renamed or removed.")
        return row

    def merge(self, item_id: str, into: str) -> None:
        """Replace a pending category with one the family has. Admin only."""
        from penzo._db._vault_migrations._tables._category_tables import _MerchantRow, _RuleRow
        from penzo.categories._errors import CategoryError
        from penzo.data import utc_now

        from ._plans._plan import _check_unlocked, _sync_plan
        from ._rows._lines import _linked, _move_lines

        locked = _sync_plan(self._family)
        limit = self.subcategory_limit()
        with self._write() as session:
            row = self._waiting(session, item_id)
            target = self._row(session, into)
            if target.owner_id is not None:
                raise CategoryError("Choose a category the family shares.")
            _check_unlocked(target, locked)
            if (row.parent_id is None) != (target.parent_id is None):
                raise CategoryError("Merge a category into a category, or a subcategory into one.")
            self._settle(session, row, f"Merged into {target.name}", "was merged")
            for table in (_RuleRow, _MerchantRow):
                for linked in _linked(session, table, {row.id}):
                    linked.category_id = target.id
            _move_lines(session, {row.id}, target.id)
            moved = self._children(session, row.id)
            for child in moved:
                child.parent_id, child.type = target.id, target.type
            if moved:
                session.flush()
                self._check_subcategories(session, target.id, locked, limit)
            row.deleted_at = utc_now()

    def _siblings(self, session: Session, parent_id: str | None) -> builtins.list[Any]:
        return [row for row in self._rows(session) if row.parent_id == parent_id]

    def _check_approvable(self, session: Session, row: Any) -> None:
        super()._check_approvable(session, row)
        from penzo._shared._names import _check_unused

        shared = [r for r in self._siblings(session, row.parent_id) if r.owner_id is None]
        _check_unused(row.name, shared, self._label)

    _to_info = staticmethod(_to_info)
