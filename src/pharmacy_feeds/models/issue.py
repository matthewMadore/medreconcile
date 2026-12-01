"""Bad data in one record."""

from dataclasses import dataclass

from pharmacy_feeds.enums import FeedName, IssueKind


@dataclass(frozen=True)
class Issue:
    """Bad data in one record."""

    kind: IssueKind
    feed: FeedName
    record_token: str
    detail: str
