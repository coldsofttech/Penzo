"""The admin's review of merchants members added."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from penzo._shared._review import _Reviewable

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

__all__: list[str] = []


class _MerchantReview(_Reviewable):
    """Merging and approving pending merchants."""

    _notice = "merchant_approval"
    _notice_entries = "_merchant_entries"

    def merge(self, item_id: str, into: str) -> None:
        """Replace a pending merchant with one the family has. Admin only."""
        from penzo.categories import CategoryError
        from penzo.data._helpers import utc_now

        with self._write() as session:
            row = self._waiting(session, item_id)
            target = self._row(session, into)
            if target.owner_id is not None:
                raise CategoryError("Choose a merchant the family shares.")
            self._settle(session, row, f"Merged into {target.name}", "was merged")
            row.deleted_at = utc_now()

    def _check_approvable(self, session: Session, row: Any) -> None:
        super()._check_approvable(session, row)
        from penzo._shared._names import _check_unused

        shared = [each for each in self._rows(session) if each.owner_id is None]
        _check_unused(row.name, shared, self._label)
