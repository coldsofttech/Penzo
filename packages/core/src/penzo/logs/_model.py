"""The log modes and the settings a user can change."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

__all__: list[str] = []


class LogMode(StrEnum):
    """How much Penzo writes to its log files."""

    OFF = "off"
    ERRORS = "errors"
    NORMAL = "normal"
    DEBUG = "debug"


@dataclass(frozen=True)
class LogSettings:
    """The log settings of one installation.

    Attributes:
        mode: How much is written.
        keep_days: Log files older than this many days are deleted (1 to 365).
        max_mb: The most space all log files take together, in megabytes (1 to 1000).
    """

    mode: LogMode = LogMode.NORMAL
    keep_days: int = 14
    max_mb: int = 50

    def __post_init__(self) -> None:
        """Check the values.

        Raises:
            ValueError: If the mode or a limit is not one that is allowed.
        """
        object.__setattr__(self, "mode", LogMode(self.mode))
        for name, most in (("keep_days", 365), ("max_mb", 1000)):
            value = getattr(self, name)
            if type(value) is not int or not 1 <= value <= most:
                raise ValueError(f"{name} must be a whole number from 1 to {most}.")
