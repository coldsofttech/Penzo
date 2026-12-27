"""The properties only institutions have."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from penzo._config import _ConfigEnum, _load_table

from ._kind_enum import InstitutionKind

if TYPE_CHECKING:
    from penzo.countries import Country

__all__: list[str] = []


class _InstitutionText(_ConfigEnum):
    """The details of an institution. It has no members, so ``Institution`` can extend it."""

    def _row(self) -> dict[str, Any]:
        # An institution's value is its name, so its row is found by the member name.
        row: dict[str, Any] = _load_table(*self._source())[self.name]
        return row

    @property
    def kind(self) -> InstitutionKind:
        """What sort of firm it is."""
        return InstitutionKind(self._row()["kind"])

    @property
    def countries(self) -> tuple[Country, ...]:
        """The countries it is offered in. Empty when it is offered everywhere."""
        from penzo.countries import Country

        return tuple(Country(code) for code in self._row().get("countries", ()))
