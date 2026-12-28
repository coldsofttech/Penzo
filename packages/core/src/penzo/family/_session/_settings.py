"""Family-wide choices the admin makes."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sqlalchemy.orm import Session, sessionmaker

__all__: list[str] = []

_FAMILY_TRANSFERS = "family_transfers"


class _SessionSettings:
    """Mixin for the settings of ``FamilySession``."""

    if TYPE_CHECKING:

        @property
        def read_only(self) -> bool: ...

        def require_admin(self) -> None: ...

        def _sessions(self) -> sessionmaker[Session]: ...

    @property
    def family_transfers(self) -> bool:
        """Whether money can be transferred between profiles. Off until the admin turns it on."""
        from penzo._db._vault_migrations._tables._vault_tables import _MetaRow

        with self._sessions()() as session:
            row = session.get(_MetaRow, _FAMILY_TRANSFERS)
            return row is not None and row.value == "on"

    def set_family_transfers(self, enabled: bool) -> None:
        """Allow or stop new transfers between profiles. Admin only.

        Transfers already made stay linked.
        """
        from penzo._db._vault_migrations._tables._vault_tables import _MetaRow

        from .._errors import ReadOnlyFamilyError

        self.require_admin()
        if self.read_only:
            raise ReadOnlyFamilyError("This family is read-only on the current plan.")
        with self._sessions().begin() as session:
            session.merge(_MetaRow(key=_FAMILY_TRANSFERS, value="on" if enabled else "off"))
