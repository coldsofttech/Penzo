"""The merchants a family added."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from penzo._shared._review import _Reviewable

if TYPE_CHECKING:
    from types import EllipsisType

    from sqlalchemy.orm import Session

    from ._model import MerchantInfo

__all__ = ["Merchants"]


class Merchants(_Reviewable):
    """Custom merchants. Get it from ``FamilySession.merchants``.

    A merchant's category is used for any description that names it.
    """

    _label = "Merchant"

    @staticmethod
    def _table() -> Any:
        from penzo._db._vault_migrations._tables._category_tables import _MerchantRow

        return _MerchantRow

    def list(self) -> list[MerchantInfo]:
        """Return the merchants the signed-in profile can use, in name order."""
        with self._family._sessions()() as session:
            rows = self._rows(session)
        return [self._to_info(row) for row in sorted(rows, key=lambda r: r.name.casefold())]

    def create(self, name: str, category_id: str) -> MerchantInfo:
        """Add a merchant and the category it belongs to."""
        from penzo._db._vault_migrations._tables._category_tables import _CategoryRow
        from penzo._shared._names import _check_unused, _clean
        from penzo.categories._plan import _check_unlocked, _sync_plan

        clean = _clean(name, self._label)
        locked = _sync_plan(self._family)
        with self._write() as session:
            category = self._row(session, category_id, _CategoryRow)
            _check_unlocked(category, locked)
            _check_unused(clean, self._rows(session), self._label)
            row = self._new(name=clean, category_id=category.id)
            session.add(row)
        return self._to_info(row)

    def update(
        self,
        merchant_id: str,
        *,
        name: str | EllipsisType = ...,
        category_id: str | EllipsisType = ...,
    ) -> MerchantInfo:
        """Change a merchant. Details left out stay as they are."""
        from penzo._db._vault_migrations._tables._category_tables import _CategoryRow
        from penzo._shared._names import _check_unused, _clean
        from penzo.categories._plan import _check_unlocked, _sync_plan

        locked = _sync_plan(self._family)
        with self._write() as session:
            row = self._changeable(session, merchant_id)
            if name is not ...:
                clean = _clean(name, self._label)
                _check_unused(clean, self._rows(session), self._label, excluding=row.id)
                row.name = clean
            if category_id is not ...:
                category = self._row(session, category_id, _CategoryRow)
                if category.id != row.category_id:
                    _check_unlocked(category, locked)
                row.category_id = category.id
        return self._to_info(row)

    def delete(self, merchant_id: str) -> None:
        """Remove a merchant."""
        from penzo.data import utc_now

        with self._write() as session:
            self._changeable(session, merchant_id).deleted_at = utc_now()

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

    def _check_approvable(self, session: Session, row: Any) -> None:
        from penzo._shared._names import _check_unused

        shared = [each for each in self._rows(session) if each.owner_id is None]
        _check_unused(row.name, shared, self._label)

    @staticmethod
    def _to_info(row: Any) -> MerchantInfo:
        from ._model import MerchantInfo

        return MerchantInfo(row.id, row.name, row.category_id, row.owner_id is None)
