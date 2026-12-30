"""A statement's file as it was imported."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class StatementFile:
    """The original file of a statement. Its contents are left out when it is printed.

    Attributes:
        file_name: The name it was imported under.
        data: The file as the bank sent it.
        password: The PDF password remembered for the account, only for one's own account.
    """

    file_name: str
    data: bytes = field(repr=False)
    password: str | None = field(default=None, repr=False)
