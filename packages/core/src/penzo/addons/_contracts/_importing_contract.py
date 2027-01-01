"""What an add-on may give the statement importer."""

from __future__ import annotations

from typing import Any, Protocol

__all__: list[str] = []


class _ImportingAddon(Protocol):
    def statement_profiles(self) -> list[dict[str, Any]]:
        """Get the bank profiles this add-on adds to Penzo's own.

        Optional. Return none without a licence.

        Returns:
            Entries with ``id``, such as ``"gb/example"`` (the country, then a name), and
            ``content``, the profile file's text. A file with no heading row is not supported.
        """
        ...
