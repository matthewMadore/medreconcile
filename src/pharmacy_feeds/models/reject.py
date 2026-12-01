"""A row that could not be read."""

from dataclasses import dataclass

from pharmacy_feeds.enums import FeedName


@dataclass(frozen=True)
class Reject:
    """A row that could not be read."""

    feed: FeedName
    line: int
    reason: str
