"""How complete and fresh a feed is."""

from dataclasses import dataclass
from datetime import datetime

from pharmacy_feeds.enums import FeedName


@dataclass(frozen=True)
class FeedStatus:
    """How complete and fresh a feed is."""

    feed: FeedName
    rows: int
    rejected: int
    newest_at: datetime | None
