"""``Institution``, built from the institution data.

``_institution.pyi`` lists the members for type checkers and editors. pre-commit regenerates it
with ``scripts/generate_stubs.py``.
"""

from __future__ import annotations

from penzo._config import _INSTITUTIONS_FILE, _config_enum

from ._institution_data import _InstitutionText
from ._kind_enum import InstitutionKind

__all__ = ["Institution", "InstitutionKind"]

Institution = _config_enum(
    "Institution",
    _INSTITUTIONS_FILE,
    "institutions",
    module=__name__,
    base=_InstitutionText,
    value="name",
)
Institution.__doc__ = (
    "Well known institutions. An account's institution is free text, so any other name works too."
)
