from __future__ import annotations

from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase

_NAMING = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class _Base(DeclarativeBase):
    """Declarative base for every Penzo table."""

    metadata = MetaData(naming_convention=_NAMING)


class _VaultBase(DeclarativeBase):
    """Declarative base for the tables inside a family's encrypted database."""

    metadata = MetaData(naming_convention=_NAMING)


__all__: list[str] = []
