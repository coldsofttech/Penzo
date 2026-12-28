"""Reading a CSV file into headings and rows, whatever its encoding and delimiter."""

from ._reader import _read as _read
from ._text import _decode as _decode

__all__: list[str] = []
