"""``NotificationKind``, built from the notification data.

``_kind_enum.pyi`` lists the members for type checkers and editors. pre-commit regenerates it
with ``scripts/generate_stubs.py``.
"""

from __future__ import annotations

from penzo._config import _NOTIFICATION_FILE, _config_enum

__all__ = ["NotificationKind"]

NotificationKind = _config_enum("NotificationKind", _NOTIFICATION_FILE, "kinds", module=__name__)
NotificationKind.__doc__ = "What a notification is about."
