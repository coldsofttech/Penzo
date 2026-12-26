from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import datetime


@dataclass(frozen=True)
class Family:
    """An immutable family record; keys and passwords are never part of it."""

    id: str
    name: str
    created_at: datetime
    deleted_at: datetime | None = None
    is_primary: bool = False


@dataclass(frozen=True)
class NewFamily:
    """A just created family and its recovery key, which cannot be read again."""

    family: Family
    recovery_key: str = field(repr=False)


@dataclass(frozen=True)
class SignInProfile:
    """A profile as shown before logging in to the family."""

    id: str
    name: str
    avatar: str
    is_admin: bool


__all__ = ["Family", "NewFamily", "SignInProfile"]
