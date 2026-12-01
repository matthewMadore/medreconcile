"""Feeds in CSV files."""

import csv
from collections.abc import Iterator
from pathlib import Path

from pharmacy_feeds.feeds.feed import Feed

FIRST_LINE = 2


class CsvFeed[Record](Feed[Record]):
    """Reads a file with a header."""

    def read_rows(self, path: Path) -> Iterator[tuple[int, dict[str, str]]]:
        """Return each row by its column names."""
        with path.open(newline="") as lines:
            yield from enumerate(csv.DictReader(lines), FIRST_LINE)
