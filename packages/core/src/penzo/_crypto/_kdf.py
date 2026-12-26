from __future__ import annotations

from dataclasses import dataclass

__all__: list[str] = []

# Argon2id floor (RFC 9106, second recommended option). The time cost is raised on fast computers.
_TIME = 3
_MEMORY_KIB = 64 * 1024
_LANES = 4
_TARGET_SECONDS = 0.5
_MAX_TIME = 10
_KEY_BYTES = 32
_SALT_BYTES = 16


@dataclass(frozen=True)
class _KdfParams:
    """Argon2id settings, stored beside each wrapped key."""

    time: int
    memory_kib: int
    lanes: int

    def _is_safe(self) -> bool:
        """Return whether stored settings are within bounds, so an edited file cannot abuse them."""
        return (
            1 <= self.time <= 20
            and 8 * 1024 <= self.memory_kib <= 1024 * 1024
            and 1 <= self.lanes <= 16
        )


def _derive(password: str, salt: bytes, params: _KdfParams) -> bytes:
    """Derive a 256-bit key from a password with Argon2id."""
    import unicodedata

    from argon2.low_level import Type, hash_secret_raw

    return hash_secret_raw(
        secret=unicodedata.normalize("NFC", password).encode("utf-8"),
        salt=salt,
        time_cost=params.time,
        memory_cost=params.memory_kib,
        parallelism=params.lanes,
        hash_len=_KEY_BYTES,
        type=Type.ID,
    )


def _calibrate() -> _KdfParams:
    """Return settings for this computer: the floor, with more passes when it is fast."""
    import math
    import os
    import time

    floor = _KdfParams(_TIME, _MEMORY_KIB, _LANES)
    start = time.perf_counter()
    _derive("calibration", os.urandom(_SALT_BYTES), floor)
    elapsed = time.perf_counter() - start
    wanted = math.ceil(_TIME * _TARGET_SECONDS / elapsed) if elapsed > 0 else _TIME
    return _KdfParams(max(_TIME, min(wanted, _MAX_TIME)), _MEMORY_KIB, _LANES)
