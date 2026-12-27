"""Rules that choose what money was spent on."""

from __future__ import annotations

from penzo._engine._model import Categorisation

from ._model import RuleInfo
from ._repo import CategoryRules

__all__ = ["Categorisation", "CategoryRules", "RuleInfo"]
