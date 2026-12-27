from __future__ import annotations


class StatementError(ValueError):
    """Raised when a statement cannot be read or saved."""


class MappingRequiredError(StatementError):
    """Raised when the columns cannot be worked out, so the user has to choose them.

    Attributes:
        columns: The column headings found in the file.
        sample: The first few rows, to help choose.
    """

    def __init__(self, message: str, columns: list[str], sample: list[list[str]]) -> None:
        super().__init__(message)
        self.columns = columns
        self.sample = sample


class ImportCancelledError(StatementError):
    """Raised when an import is cancelled. Nothing has been saved."""


__all__ = ["ImportCancelledError", "MappingRequiredError", "StatementError"]
