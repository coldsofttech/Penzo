"""The merchants a family can use: those Penzo ships and those it added."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from penzo._shared._review import _Reviewable

if TYPE_CHECKING:
    import builtins
    from types import EllipsisType

    from sqlalchemy.orm import Session

    from ._model import MerchantInfo
    from ._region_enum import MerchantRegion
    from ._type_enum import MerchantType
    from ._types import MerchantTypeInfo

__all__ = ["Merchants"]


class Merchants(_Reviewable):
    """Shipped and custom merchants. Get it from ``FamilySession.merchants``.

    A merchant's category is used for any description that names it.
    """

    _label = "Merchant"

    @staticmethod
    def _table() -> Any:
        from penzo._db._vault_migrations._tables._category_tables import _MerchantRow

        return _MerchantRow

    def list(self) -> list[MerchantInfo]:
        """Return the merchants the signed-in profile can use, in name order."""
        from penzo.categories._plan import _sync_plan

        from ._seed import _sync_merchants

        # The categories come first: an add-on's merchants need theirs.
        _sync_plan(self._family)
        _sync_merchants(self._family)
        with self._family._sessions()() as session:
            rows = self._rows(session)
        return [self._to_info(row) for row in sorted(rows, key=lambda r: r.name.casefold())]

    def custom_limit(self) -> int | None:
        """Return how many merchants of its own the plan allows. None is no limit."""
        return self._family._families._custom_merchant_limit()

    def types(self) -> builtins.list[MerchantTypeInfo]:
        """Return the types a merchant can have, those needing a license marked unavailable."""
        from ._types import _all_types

        return _all_types(self._family)

    def create(
        self,
        name: str,
        category_id: str,
        *,
        type: MerchantType | str | None = None,
        region: MerchantRegion | str | None = None,
    ) -> MerchantInfo:
        """Add a merchant, the category it belongs to and, if wanted, its type and region.

        Raises:
            CategoryLimitError: If the plan allows no more.
        """
        from penzo._db._vault_migrations._tables._category_tables import _CategoryRow
        from penzo._shared._names import _check_unused, _clean
        from penzo.categories._plan import _check_room, _check_unlocked, _sync_plan

        from ._regions import _region_code
        from ._seed import _sync_merchants

        clean = _clean(name, self._label)
        from ._types import _type_code

        kind = _type_code(type, self._family)
        where = _region_code(region)
        locked = _sync_plan(self._family)
        _sync_merchants(self._family)
        limit = self.custom_limit()
        with self._write() as session:
            category = self._row(session, category_id, _CategoryRow)
            _check_unlocked(category, locked)
            _check_unused(clean, self._rows(session), self._label)
            row = self._new(name=clean, category_id=category.id, type=kind, region=where)
            session.add(row)
            session.flush()
            _check_room(self._custom_count(session), limit, "merchants of your own")
        return self._to_info(row)

    def update(
        self,
        merchant_id: str,
        *,
        name: str | EllipsisType = ...,
        category_id: str | EllipsisType = ...,
        type: MerchantType | str | EllipsisType | None = ...,
        region: MerchantRegion | str | EllipsisType | None = ...,
    ) -> MerchantInfo:
        """Change a merchant. Details left out stay as they are; ``None`` clears type or region.

        Only the category of a shipped merchant can be changed.
        """
        from penzo._db._vault_migrations._tables._category_tables import _CategoryRow
        from penzo._shared._names import _check_unused, _clean
        from penzo.categories._plan import _check_unlocked, _sync_plan

        from ._system import _check_only_category

        locked = _sync_plan(self._family)
        with self._write() as session:
            row = self._changeable(session, merchant_id)
            if row.system:
                _check_only_category(row, name=name, type=type, region=region)
            if name is not ...:
                clean = _clean(name, self._label)
                _check_unused(clean, self._rows(session), self._label, excluding=row.id)
                row.name = clean
            if category_id is not ...:
                category = self._row(session, category_id, _CategoryRow)
                if category.id != row.category_id:
                    _check_unlocked(category, locked)
                row.category_id = category.id
            # A type the merchant already has can be kept after its license ends.
            if type is not ... and type != row.type:
                from ._types import _type_code

                row.type = _type_code(type, self._family)
            if region is not ...:
                from ._regions import _region_code

                row.region = _region_code(region)
        return self._to_info(row)

    def delete(self, merchant_id: str) -> None:
        """Remove a merchant. Those Penzo ships stay."""
        from penzo.categories._errors import CategoryError
        from penzo.data import utc_now

        with self._write() as session:
            row = self._changeable(session, merchant_id)
            if row.system:
                raise CategoryError("A merchant Penzo ships cannot be removed.")
            row.deleted_at = utc_now()

    def merge(self, item_id: str, into: str) -> None:
        """Replace a pending merchant with one the family has. Admin only."""
        from penzo.categories._errors import CategoryError
        from penzo.data import utc_now

        with self._write() as session:
            row = self._waiting(session, item_id)
            target = self._row(session, into)
            if target.owner_id is not None:
                raise CategoryError("Choose a merchant the family shares.")
            self._settle(session, row, f"Merged into {target.name}", "was merged")
            row.deleted_at = utc_now()

    def _custom_count(self, session: Session) -> int:
        """Count the merchants the family added, whoever can see them."""
        from sqlalchemy import func, select

        table = self._table()
        query = select(func.count()).where(table.system.is_(False), table.deleted_at.is_(None))
        return session.scalar(query) or 0

    def _check_approvable(self, session: Session, row: Any) -> None:
        from penzo._shared._names import _check_unused

        shared = [each for each in self._rows(session) if each.owner_id is None]
        _check_unused(row.name, shared, self._label)

    @staticmethod
    def _to_info(row: Any) -> MerchantInfo:
        from ._model import MerchantInfo
        from ._region_enum import MerchantRegion
        from ._types import _stored_type

        kind = _stored_type(row.type)
        shared = row.owner_id is None
        region = MerchantRegion(row.region) if row.region else None
        return MerchantInfo(row.id, row.name, row.category_id, shared, kind, row.system, region)
