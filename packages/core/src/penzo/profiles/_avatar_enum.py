"""``Avatar``, built from the avatar data.

``_avatar_enum.pyi`` lists the members for type checkers and editors. pre-commit regenerates it
with ``scripts/generate_stubs.py``.
"""

from __future__ import annotations

from penzo._config import _PROFILES_FILE, _config_enum

__all__ = ["Avatar"]

Avatar = _config_enum("Avatar", _PROFILES_FILE, "avatars", module=__name__)
Avatar.__doc__ = "A built-in profile avatar. Front ends choose the picture for each one."
