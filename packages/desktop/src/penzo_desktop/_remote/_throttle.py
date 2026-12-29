"""Slows down guessing: too many recent failures and further attempts are refused."""

from __future__ import annotations

import time
from collections import deque
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable


class _Throttle:
    """Counts failures over a sliding window.

    One count is shared by every device: behind a tunnel they all arrive from the same address.
    """

    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self._clock = clock
        self._failures: deque[float] = deque()

    def _blocked(self) -> bool:
        from penzo_desktop._settings import _THROTTLE

        oldest = self._clock() - _THROTTLE["window_seconds"]
        while self._failures and self._failures[0] <= oldest:
            self._failures.popleft()
        return len(self._failures) >= int(_THROTTLE["max_failures"])

    def _failed(self) -> None:
        self._failures.append(self._clock())
