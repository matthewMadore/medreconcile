"""Anonymizing of every feed in a folder."""

from pathlib import Path

from pharmacy_feeds.anonymize.anonymize_csv import anonymize_csv
from pharmacy_feeds.anonymize.anonymize_json import anonymize_json
from pharmacy_feeds.anonymize.anonymizer import Anonymizer
from pharmacy_feeds.catalog import CATALOGS
from pharmacy_feeds.feeds import FEEDS, CsvFeed


def anonymize_folder(source: Path, target: Path, anonymizer: Anonymizer) -> int:
    """Write a safe copy of every feed and return the rows."""
    target.mkdir(parents=True, exist_ok=True, mode=0o700)
    count = 0
    for feed in FEEDS:
        write = anonymize_csv if isinstance(feed, CsvFeed) else anonymize_json
        count += write(
            source / feed.file_name, target / feed.file_name, CATALOGS[feed.name], anonymizer
        )
    return count
