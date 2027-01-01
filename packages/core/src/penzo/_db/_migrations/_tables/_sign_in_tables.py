from __future__ import annotations

from datetime import datetime

from sqlalchemy import Boolean, ForeignKey, LargeBinary, String, false
from sqlalchemy.orm import Mapped, mapped_column

from penzo._db._base import _Base
from penzo._db._types import _UtcDateTime

__all__: list[str] = []


class _SignInRow(_Base):
    """What is needed before logging in to a family to choose a profile and sign in to it.

    The name and avatar are copies of the profile in the encrypted database. The admin has no
    wrapped key here: the family password is theirs.
    """

    __tablename__ = "sign_in"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)  # the profile's ID
    family_id: Mapped[str] = mapped_column(String(36), ForeignKey("family.id"), index=True)
    name: Mapped[str] = mapped_column(String(60))
    avatar: Mapped[str] = mapped_column(String(20))
    is_admin: Mapped[bool] = mapped_column(Boolean(), default=False, server_default=false())
    archived: Mapped[bool] = mapped_column(Boolean(), default=False, server_default=false())
    must_change: Mapped[bool] = mapped_column(Boolean(), default=False, server_default=false())
    created_at: Mapped[datetime] = mapped_column(_UtcDateTime())
    kdf_salt: Mapped[bytes | None] = mapped_column(LargeBinary(), default=None)
    kdf_time: Mapped[int | None] = mapped_column(default=None)
    kdf_memory_kib: Mapped[int | None] = mapped_column(default=None)
    kdf_lanes: Mapped[int | None] = mapped_column(default=None)
    password_wrap: Mapped[bytes | None] = mapped_column(LargeBinary(), default=None)
    failed_attempts: Mapped[int] = mapped_column(default=0, server_default="0")
    locked_until: Mapped[datetime | None] = mapped_column(_UtcDateTime(), default=None)
