"""Feeds of JSON records, one per line."""

import json
from collections.abc import Iterator
from decimal import Decimal
from pathlib import Path
from typing import Any

from pharmacy_feeds.feeds.feed import Feed


class JsonFeed[Record](Feed[Record]):
    """Reads FHIR resources, one per line as in Bulk Data exports."""

    def read_rows(self, path: Path) -> Iterator[tuple[int, Any]]:
        """Return each record, or None for a line that is not JSON."""
        with path.open() as lines:
            for number, line in enumerate(lines, 1):
                yield number, _parse_line(line)


def _parse_line(line: str) -> Any:
    """Return the record, or None so that parsing rejects it."""
    try:
        return json.loads(line, parse_float=Decimal)
    except json.JSONDecodeError:
        return None
