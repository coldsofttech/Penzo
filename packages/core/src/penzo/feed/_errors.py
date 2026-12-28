"""What can go wrong with the feed."""

__all__: list[str] = []


class FeedError(Exception):
    """The feed could not be used, for example because its signature is wrong."""


class FeedUnavailableError(FeedError):
    """The feed could not be downloaded."""
