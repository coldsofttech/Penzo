"""Downloading a file of the feed over HTTPS."""

from __future__ import annotations

from ._errors import FeedUnavailableError

__all__: list[str] = []


def _download(url: str, max_bytes: int, timeout: float) -> bytes:
    """Return the file at ``url``. Nothing that identifies the computer is sent.

    Raises:
        FeedUnavailableError: If it is not HTTPS, cannot be read, or is too large.
    """
    from http.client import HTTPException
    from urllib.request import Request, urlopen

    if not url.startswith("https://"):
        raise FeedUnavailableError("The feed is only read over HTTPS.")
    request = Request(url, headers={"User-Agent": "penzo"})  # noqa: S310
    try:
        with urlopen(request, timeout=timeout) as response:  # noqa: S310
            if not response.geturl().startswith("https://"):
                raise FeedUnavailableError("The feed is only read over HTTPS.")
            data: bytes = response.read(max_bytes + 1)
    except (OSError, HTTPException) as exc:
        raise FeedUnavailableError("The update feed could not be reached.") from exc
    if len(data) > max_bytes:
        raise FeedUnavailableError("The update feed sent more than expected.")
    return data
