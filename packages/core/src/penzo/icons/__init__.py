"""The free Bootstrap icons a category can show. Add-ons add more."""

from __future__ import annotations

from ._catalog import is_icon, list_icons, search_icons
from ._icon_enum import Icon
from ._model import IconInfo

__all__ = ["Icon", "IconInfo", "is_icon", "list_icons", "search_icons"]
