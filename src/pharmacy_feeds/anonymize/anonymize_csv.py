"""Anonymizing of a CSV feed."""

import csv
from pathlib import Path

from pharmacy_feeds.anonymize.anonymizer import Anonymizer
from pharmacy_feeds.anonymize.leak_check import check_for_leaks
from pharmacy_feeds.anonymize.private_file import private_file
from pharmacy_feeds.catalog import classify
from pharmacy_feeds.enums import PiiKind


def anonymize_csv(
    source: Path, target: Path, catalog: dict[str, PiiKind], anonymizer: Anonymizer
) -> int:
    """Write a safe copy and return the number of rows."""
    count = 0
    with private_file(target) as output, source.open(newline="") as lines:
        reader = csv.DictReader(lines)
        columns = list(reader.fieldnames or [])
        kinds = classify(columns, catalog)
        writer = csv.DictWriter(output, columns)
        writer.writeheader()
        for row in reader:
            replaced = {name: anonymizer.replace(kinds[name], row[name], "") for name in columns}
            check_for_leaks(row, replaced, kinds)
            writer.writerow(replaced)
            count += 1
    return count
