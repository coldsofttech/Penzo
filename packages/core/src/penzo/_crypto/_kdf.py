from __future__ import annotations

from dataclasses import dataclass

from ._settings import _settings

__all__: list[str] = []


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
        hash_len=_settings()["key_bytes"],
        type=Type.ID,
    )


def _calibrate() -> _KdfParams:
    """Return settings for this computer: the floor, with more passes when it is fast."""
    import math
    import os
    import time

    settings = _settings()
    least, memory_kib, lanes = settings["time"], settings["memory_kib"], settings["lanes"]
    floor = _KdfParams(least, memory_kib, lanes)
    start = time.perf_counter()
    _derive("calibration", os.urandom(settings["salt_bytes"]), floor)
    elapsed = time.perf_counter() - start
    wanted = math.ceil(least * settings["target_seconds"] / elapsed) if elapsed > 0 else least
    return _KdfParams(max(least, min(wanted, settings["max_time"])), memory_kib, lanes)
