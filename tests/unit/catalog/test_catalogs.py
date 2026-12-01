"""Tests of the catalogs."""

from pharmacy_feeds.catalog import CATALOGS
from pharmacy_feeds.enums import FeedName
from tests.headers import HEADERS


def test_every_feed_has_a_catalog() -> None:
    assert set(CATALOGS) == set(FeedName)


def test_every_column_is_classified() -> None:
    for feed, columns in HEADERS.items():
        assert list(CATALOGS[FeedName(feed)]) == columns
