"""The throwaway data of ``--demo``, optionally filled from a sample data file."""

from __future__ import annotations

from ._file import _DemoDataError, _find_data_file, _read_data_file
from ._folder import _demo_data, _sign_in_hint

__all__ = [
    "_DemoDataError",
    "_demo_data",
    "_find_data_file",
    "_read_data_file",
    "_sign_in_hint",
]
