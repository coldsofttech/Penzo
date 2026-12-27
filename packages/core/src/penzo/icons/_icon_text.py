"""What an ``Icon`` offers beyond its value."""

from __future__ import annotations

from penzo._config import _ConfigEnum

__all__: list[str] = []


class _IconText(_ConfigEnum):
    @property
    def full_name(self) -> str:
        """The name in words, such as ``Piggy bank``."""
        return self.value.replace("-", " ").capitalize()
