"""What the home page asks a signed-in family."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

if TYPE_CHECKING:
    from .._home._home_model import GettingStarted, PlanUsage
    from ._core import FamilySession

__all__: list[str] = []


class _SessionHome:
    """Mixin for the figures of ``FamilySession`` that the home page shows."""

    if TYPE_CHECKING:

        def _check_ready(self) -> None: ...

    def plan_usage(self) -> tuple[PlanUsage, ...]:
        """Return each of the plan's limits with how much of it is used.

        Account limits and counts are the signed-in profile's; the rest are the family's.
        """
        from .._home._usage import _plan_usage

        self._check_ready()
        return _plan_usage(cast("FamilySession", self))

    def getting_started(self) -> GettingStarted:
        """Return the signed-in profile's first steps, and whether each is done.

        Only the admin has the step of adding profiles. Once all are done they stay finished.
        """
        from .._home._started import _getting_started

        self._check_ready()
        return _getting_started(cast("FamilySession", self))
