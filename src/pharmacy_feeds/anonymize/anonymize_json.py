"""Anonymizing of a feed of JSON records, one per line."""

import json
import logging
from pathlib import Path

from pharmacy_feeds.anonymize.anonymizer import Anonymizer
from pharmacy_feeds.anonymize.json_paths import Json, flatten, transform
from pharmacy_feeds.anonymize.leak_check import check_for_leaks
from pharmacy_feeds.anonymize.private_file import private_file
from pharmacy_feeds.catalog import classify
from pharmacy_feeds.enums import PiiKind

logger = logging.getLogger(__name__)
PERSON_PATH = "id"


def anonymize_json(
    source: Path, target: Path, catalog: dict[str, PiiKind], anonymizer: Anonymizer
) -> int:
    """Write a safe copy and return the number of records.

    A line that cannot be read could hold anything, so it is left out.
    """
    count = 0
    with private_file(target) as output, source.open() as lines:
        for line in lines:
            record = parse_record(line)
            if record is None:
                logger.warning("left out an unreadable line of %s", source.name)
                continue
            replaced = anonymize_record(record, catalog, anonymizer)
            output.write(json.dumps(replaced) + "\n")
            count += 1
    return count


def parse_record(line: str) -> Json | None:
    """Return a record, or None if the line is not one."""
    try:
        record = json.loads(line)
    except json.JSONDecodeError:
        return None
    return record if isinstance(record, dict) else None


def anonymize_record(record: Json, catalog: dict[str, PiiKind], anonymizer: Anonymizer) -> Json:
    """Return one record with every personal value replaced."""
    kinds: dict[str, PiiKind] = {}

    def change(position: str, path: str, value: str) -> str:
        """Replace one value."""
        kinds[position] = classify([path], catalog)[path]
        return anonymizer.replace(kinds[position], value, record.get(PERSON_PATH, ""))

    replaced = transform(record, change)
    check_for_leaks(flatten(record), flatten(replaced), kinds)
    return replaced
