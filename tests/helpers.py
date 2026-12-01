"""Writing of feeds for tests."""

import csv
import json
from pathlib import Path
from typing import Any

from pharmacy_feeds.feeds import FEEDS, CsvFeed
from tests.headers import HEADERS

type Feeds = dict[str, list[dict[str, Any]]]


def read_json(path: Path) -> Any:
    """Return the content of a data file."""
    return json.loads(path.read_text())


def write_feeds(folder: Path, feeds: Feeds) -> Path:
    """Write every feed as its file and return the folder."""
    folder.mkdir(parents=True, exist_ok=True)
    for feed in FEEDS:
        rows, path = feeds.get(feed.name, []), folder / feed.file_name
        if isinstance(feed, CsvFeed):
            with path.open("w", newline="") as output:
                writer = csv.DictWriter(output, HEADERS[feed.name])
                writer.writeheader()
                writer.writerows(rows)
        else:
            path.write_text("".join(json.dumps(row) + "\n" for row in rows))
    return folder
