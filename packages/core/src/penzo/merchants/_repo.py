"""The merchants a family can use: those Penzo ships and those it added."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from ._approval import _MerchantReview

if TYPE_CHECKING:
    import builtins
    from types import EllipsisType

    from sqlalchemy.orm import Session

    from ._fields._types import MerchantTypeInfo
    from ._model import MerchantInfo
    from ._region_enum import MerchantRegion
    from ._type_enum import MerchantType

__all__ = ["Merchants"]


class Merchants(_MerchantReview):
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
        from penzo.categories._plans._plan import _sync_plan

        from ._fields._info import _merchant_info
        from ._shipped._keywords import _shipped_words
        from ._shipped._seed import _sync_merchants

        # The categories come first: an add-on's merchants need theirs.
        _sync_plan(self._family)
        _sync_merchants(self._family)
        with self._family._sessions()() as session:
            rows = self._rows(session)
        words = _shipped_words(self._family)
        return [_merchant_info(row, words) for row in sorted(rows, key=lambda r: r.name.casefold())]

    def custom_limit(self) -> int | None:
        """Return how many merchants of its own the plan allows. None is no limit."""
        return self._family._families._custom_merchant_limit()

    def keywords_allowed(self) -> bool:
        """Say whether the plan lets the family add its own keywords."""
        return self._family._families._merchant_keywords()

    def types(self) -> builtins.list[MerchantTypeInfo]:
        """Return the types a merchant can have, those needing a license marked unavailable."""
        from ._fields._types import _all_types

        return _all_types(self._family)

    def create(
        self,
        name: str,
        category_id: str,
        *,
        type: MerchantType | str | None = None,
        region: MerchantRegion | str | None = None,
        added_keywords: builtins.list[str] | None = None,
    ) -> MerchantInfo:
        """Add a merchant, the category it belongs to and, if wanted, its type and region.

        Raises:
            CategoryLimitError: If the plan allows no more, or no keywords of your own.
        """
        from penzo._db._vault_migrations._tables._category_tables import _CategoryRow
        from penzo._shared._names import _check_unused, _clean
        from penzo.categories._plans._plan import _check_room, _check_unlocked, _sync_plan

        from ._fields._regions import _region_code
        from ._shipped._keywords import _check_may_add, _clean_keywords
        from ._shipped._seed import _sync_merchants

        clean = _clean(name, self._label)
        from ._fields._types import _type_code

        kind = _type_code(type, self._family)
        where = _region_code(region)
        words = _clean_keywords(added_keywords or [], ())
        _check_may_add(self._family, words, [])
        locked = _sync_plan(self._family)
        _sync_merchants(self._family)
        limit = self.custom_limit()
        with self._write() as session:
            category = self._row(session, category_id, _CategoryRow)
            _check_unlocked(category, locked)
            _check_unused(clean, self._rows(session), self._label)
            row = self._new(
                name=clean, category_id=category.id, type=kind, region=where, keywords=words
            )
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
        added_keywords: builtins.list[str] | EllipsisType = ...,
    ) -> MerchantInfo:
        """Change a merchant. Details left out stay as they are; ``None`` clears type or region.

        Only the category and added keywords of a shipped merchant can be changed.
        ``added_keywords`` replaces the family's own words.
        """
        from penzo._db._vault_migrations._tables._category_tables import _CategoryRow
        from penzo._shared._names import _check_unused, _clean
        from penzo.categories._plans._plan import _check_unlocked, _sync_plan

        from ._shipped._keywords import _check_may_add, _clean_keywords, _shipped_words
        from ._shipped._system import _check_only_category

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
                from ._fields._types import _type_code

                row.type = _type_code(type, self._family)
            if region is not ...:
                from ._fields._regions import _region_code

                row.region = _region_code(region)
            if added_keywords is not ...:
                shipped = _shipped_words(self._family).get(row.id, ())
                words = _clean_keywords(added_keywords, shipped)
                _check_may_add(self._family, words, row.keywords or [])
                row.keywords = words
        return self._to_info(row)

    def delete(self, merchant_id: str) -> None:
        """Remove a merchant. Those Penzo ships stay."""
        from penzo.categories import CategoryError
        from penzo.data._helpers import utc_now

        with self._write() as session:
            row = self._changeable(session, merchant_id)
            if row.system:
                raise CategoryError("A merchant Penzo ships cannot be removed.")
            row.deleted_at = utc_now()

    def _custom_count(self, session: Session) -> int:
        """Count the merchants the family added, whoever can see them."""
        from sqlalchemy import func, select

        table = self._table()
        query = select(func.count()).where(table.system.is_(False), table.deleted_at.is_(None))
        return session.scalar(query) or 0

    def _to_info(self, row: Any) -> MerchantInfo:
        from ._fields._info import _merchant_info
        from ._shipped._keywords import _shipped_words

        return _merchant_info(row, _shipped_words(self._family))
