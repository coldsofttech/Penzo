"""``InstitutionKind``, built from the institution data.

``_kind_enum.pyi`` lists the members for type checkers and editors. pre-commit regenerates it
with ``scripts/generate_stubs.py``.
"""

from __future__ import annotations

from penzo._config import _INSTITUTIONS_FILE, _config_enum

__all__ = ["InstitutionKind"]

InstitutionKind = _config_enum("InstitutionKind", _INSTITUTIONS_FILE, "kinds", module=__name__)
InstitutionKind.__doc__ = (
    "What sort of firm an institution is. A general label, not a statement about its licences."
)
