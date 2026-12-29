"""Store and open a family's data key on its row."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from penzo._db._migrations._tables._family_tables import _FamilyRow
    from penzo._db._migrations._tables._sign_in_tables import _SignInRow

__all__: list[str] = []


def _seal_password(row: _FamilyRow | _SignInRow, data_key: bytearray, password: str) -> None:
    """Wrap the data key under the password, with a new salt."""
    import os

    from penzo._crypto._kdf import _calibrate, _derive
    from penzo._crypto._wrap import _wrap

    params = _calibrate()
    row.kdf_salt = os.urandom(16)
    row.kdf_time, row.kdf_memory_kib, row.kdf_lanes = params.time, params.memory_kib, params.lanes
    key = _derive(password, row.kdf_salt, params)
    row.password_wrap = _wrap(key, data_key, f"{row.id}:password")


def _open_with_password(row: _FamilyRow | _SignInRow, password: str) -> bytearray | None:
    """Return the data key, or None when the password is wrong."""
    from penzo._crypto._kdf import _derive, _KdfParams
    from penzo._crypto._wrap import _unwrap

    if row.password_wrap is None:
        return None
    # A row with a wrap always has the settings it was made with.
    assert row.kdf_salt is not None  # noqa: S101
    assert row.kdf_time is not None  # noqa: S101
    assert row.kdf_memory_kib is not None  # noqa: S101
    assert row.kdf_lanes is not None  # noqa: S101
    params = _KdfParams(row.kdf_time, row.kdf_memory_kib, row.kdf_lanes)
    if not params._is_safe():
        return None
    key = _derive(password, row.kdf_salt, params)
    return _unwrap(key, row.password_wrap, f"{row.id}:password")


def _spend_derivation_time(password: object) -> None:
    """Take as long as checking a password, so an unknown name does not answer faster."""
    from penzo._crypto._kdf import _calibrate, _derive

    if isinstance(password, str):
        _derive(password, bytes(16), _calibrate())


def _seal_recovery(row: _FamilyRow, data_key: bytearray) -> str:
    """Wrap the data key under a new recovery key and return that key, to be shown once."""
    import os

    from penzo._crypto._recovery import (
        _derive_from_recovery,
        _new_recovery_key,
        _parse_recovery_key,
    )
    from penzo._crypto._wrap import _wrap

    recovery_key = _new_recovery_key()
    raw = _parse_recovery_key(recovery_key)
    assert raw is not None  # noqa: S101 - a key made here always parses
    row.recovery_salt = os.urandom(16)
    key = _derive_from_recovery(raw, row.recovery_salt)
    row.recovery_wrap = _wrap(key, data_key, f"{row.id}:recovery")
    return recovery_key


def _open_with_recovery(row: _FamilyRow, recovery_key: str) -> bytearray | None:
    """Return the data key, or None when the recovery key is wrong or malformed."""
    from penzo._crypto._recovery import _derive_from_recovery, _parse_recovery_key
    from penzo._crypto._wrap import _unwrap

    raw = _parse_recovery_key(recovery_key)
    if raw is None:
        return None
    key = _derive_from_recovery(raw, row.recovery_salt)
    return _unwrap(key, row.recovery_wrap, f"{row.id}:recovery")
