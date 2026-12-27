"""``Icon``, built from the free icon data.

``_icon_enum.pyi`` lists the members for type checkers and editors. pre-commit regenerates it
with ``scripts/generate_stubs.py``.
"""

from __future__ import annotations

from penzo._config import _ICONS_FILE, _config_enum

from ._icon_text import _IconText

__all__ = ["Icon"]


Icon = _config_enum("Icon", _ICONS_FILE, "icons", module=__name__, base=_IconText)
Icon.__doc__ = "A free category icon. Add-ons add more, which are passed by name."
