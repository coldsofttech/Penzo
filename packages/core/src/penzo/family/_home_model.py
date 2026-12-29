"""What the home page's built-in figures look like."""

from __future__ import annotations

from dataclasses import dataclass

__all__ = ["GettingStarted", "PlanUsage", "StartStep", "TotalCurrencies"]


@dataclass(frozen=True)
class PlanUsage:
    """How much of one of the plan's limits is used. A ``limit`` of None is no limit."""

    key: str
    used: int
    limit: int | None


@dataclass(frozen=True)
class StartStep:
    """One thing to do when starting out, and whether it has been done."""

    key: str
    done: bool


@dataclass(frozen=True)
class GettingStarted:
    """A profile's first steps. ``finished`` ones have no steps and never come back."""

    finished: bool
    steps: tuple[StartStep, ...] = ()


@dataclass(frozen=True)
class TotalCurrencies:
    """Which currencies have total cards. ``available`` is False without Pro."""

    available: bool
    currencies: tuple[str, ...] = ()
    hidden: tuple[str, ...] = ()
