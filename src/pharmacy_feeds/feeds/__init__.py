"""Files that arrive from the hospital's systems."""

from pharmacy_feeds.feeds.all_feeds import FEEDS
from pharmacy_feeds.feeds.csv_feed import CsvFeed
from pharmacy_feeds.feeds.feed import Feed
from pharmacy_feeds.feeds.json_feed import JsonFeed

__all__ = [
    "CsvFeed",
    "FEEDS",
    "Feed",
    "JsonFeed",
]
