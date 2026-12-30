"""A file an export made, ready to be saved."""

from __future__ import annotations

from dataclasses import dataclass, field

__all__: list[str] = []


@dataclass(frozen=True)
class ExportFile:
    """A file's suggested name, media type and content, which is left out when printed."""

    file_name: str
    media_type: str
    content: bytes = field(repr=False)

    def as_dict(self) -> dict[str, str]:
        """Return the file as JSON can carry it, with the content in base64."""
        import base64

        return {
            "file_name": self.file_name,
            "media_type": self.media_type,
            "data": base64.b64encode(self.content).decode("ascii"),
        }
