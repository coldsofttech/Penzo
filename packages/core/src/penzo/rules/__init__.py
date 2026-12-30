"""Rules that choose what money was spent on."""

from __future__ import annotations

from penzo._engine import Categorisation

from ._managing._repo import CategoryRules
from ._shapes._model import RuleInfo

__all__ = ["Categorisation", "CategoryRules", "RuleInfo"]
