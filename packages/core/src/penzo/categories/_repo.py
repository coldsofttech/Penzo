"""The categories a family uses."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from penzo._shared._review import _Reviewable

if TYPE_CHECKING:
    import builtins

    from sqlalchemy.orm import Session

    from ._model import CategoryInfo
    from ._type_enum import CategoryType

__all__ = ["Categories"]


class Categories(_Reviewable):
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
        with self._family._sessions()() as session:
            rows = self._rows(session)
        rows.sort(key=lambda row: (row.position, row.name.casefold()))
        return [self._to_info(row) for row in rows]

    def create(
        self, name: str, *, parent_id: str | None = None, type: CategoryType | str = "spend"
    ) -> CategoryInfo:
        """Add a category, or a subcategory of ``parent_id``, which gives it its type.

        Raises:
            CategoryError: If a detail is not allowed.
            DuplicateCategoryError: If the name is already in use beside it.
        """
        from penzo._shared._names import _check_unused, _clean
        from penzo.categories._errors import CategoryError

        from ._type_enum import CategoryType

        clean = _clean(name, self._label)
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
                parent_id, kind = parent.id, parent.type
            _check_unused(clean, self._siblings(session, parent_id), self._label)
            row = self._new(name=clean, type=kind, parent_id=parent_id)
            session.add(row)
        return self._to_info(row)

    def rename(self, category_id: str, name: str) -> CategoryInfo:
        """Rename a category. Only the admin may rename one the family shares."""
        from penzo._shared._names import _check_unused, _clean

        clean = _clean(name, self._label)
        with self._write() as session:
            row = self._changeable(session, category_id)
            siblings = self._siblings(session, row.parent_id)
            _check_unused(clean, siblings, self._label, excluding=row.id)
            row.name = clean
        return self._to_info(row)

    def delete(self, category_id: str) -> None:
        """Remove a category, its subcategories and the rules that choose them.

        Raises:
            CategoryError: If it is one that cannot be removed, such as Transfers.
        """
        from penzo._db._vault_migrations._tables._category_tables import _MerchantRow, _RuleRow
        from penzo.categories._errors import CategoryError
        from penzo.data import utc_now

        with self._write() as session:
            row = self._changeable(session, category_id)
            if row.system:
                raise CategoryError(f"{row.name} cannot be removed. You can rename it.")
            gone = [row, *(each for each in self._rows(session) if each.parent_id == row.id)]
            ids = {each.id for each in gone}
            now = utc_now()
            for each in gone:
                each.deleted_at = now
            for rule in self._linked(session, _RuleRow, ids):
                rule.deleted_at = now
            for merchant in self._linked(session, _MerchantRow, ids):
                merchant.category_id = None

    def merge(self, item_id: str, into: str) -> None:
        """Replace a pending category with one the family has. Admin only."""
        from penzo._db._vault_migrations._tables._category_tables import _MerchantRow, _RuleRow
        from penzo.categories._errors import CategoryError
        from penzo.data import utc_now

        with self._write() as session:
            row = self._waiting(session, item_id)
            target = self._row(session, into)
            if target.owner_id is not None:
                raise CategoryError("Choose a category the family shares.")
            if (row.parent_id is None) != (target.parent_id is None):
                raise CategoryError("Merge a category into a category, or a subcategory into one.")
            self._settle(session, row, f"Merged into {target.name}", "was merged")
            for table in (_RuleRow, _MerchantRow):
                for linked in self._linked(session, table, {row.id}):
                    linked.category_id = target.id
            for child in self._children(session, row.id):
                child.parent_id, child.type = target.id, target.type
            row.deleted_at = utc_now()

    def _siblings(self, session: Session, parent_id: str | None) -> builtins.list[Any]:
        return [row for row in self._rows(session) if row.parent_id == parent_id]

    def _check_approvable(self, session: Session, row: Any) -> None:
        from penzo._shared._names import _check_unused

        shared = [r for r in self._siblings(session, row.parent_id) if r.owner_id is None]
        _check_unused(row.name, shared, self._label)

    def _children(self, session: Session, parent_id: str) -> builtins.list[Any]:
        from sqlalchemy import select

        table = self._table()
        query = select(table).where(table.parent_id == parent_id, table.deleted_at.is_(None))
        return list(session.scalars(query))

    @staticmethod
    def _linked(session: Session, table: Any, ids: set[str]) -> builtins.list[Any]:
        """Return every profile's rows that point at one of the categories."""
        from sqlalchemy import select

        query = select(table).where(table.category_id.in_(ids), table.deleted_at.is_(None))
        return list(session.scalars(query))

    @staticmethod
    def _to_info(row: Any) -> CategoryInfo:
        from ._model import CategoryInfo
        from ._type_enum import CategoryType

        return CategoryInfo(
            id=row.id,
            name=row.name,
            type=CategoryType(row.type),
            parent_id=row.parent_id,
            system=row.system,
            shared=row.owner_id is None,
        )
