"""Tests of anonymize_csv."""

import csv
from pathlib import Path

import pytest

from pharmacy_feeds.anonymize.anonymize_csv import anonymize_csv
from pharmacy_feeds.anonymize.anonymizer import Anonymizer
from pharmacy_feeds.anonymize.keyed_hash import KeyedHash
from pharmacy_feeds.catalog import UnclassifiedFieldError
from pharmacy_feeds.catalog.staff import STAFF_FIELDS
from tests.constants import HASH_KEY

INPUT = """staff_id,first_name,last_name
S0000000001,Ana,Brook
S0000000002,Ben,Hale
"""


def test_anonymize_csv(tmp_path: Path) -> None:
    source, target = tmp_path / "staff.csv", tmp_path / "safe.csv"
    source.write_text(INPUT)

    count = anonymize_csv(source, target, STAFF_FIELDS, Anonymizer(KeyedHash(HASH_KEY)))

    with target.open(newline="") as lines:
        rows = list(csv.DictReader(lines))
    assert count == len(rows) == 2
    assert list(rows[0]) == ["staff_id", "first_name", "last_name"]
    text = target.read_text()
    personal = ["S0000000001", "S0000000002", "Ana", "Brook", "Ben", "Hale"]
    assert [value for value in personal if value in text] == []


def test_a_new_column_stops_the_run(tmp_path: Path) -> None:
    source, target = tmp_path / "staff.csv", tmp_path / "safe.csv"
    source.write_text("staff_id,home_address\nS0000000001,1 Main St\n")

    with pytest.raises(UnclassifiedFieldError, match="home_address"):
        anonymize_csv(source, target, STAFF_FIELDS, Anonymizer(KeyedHash(HASH_KEY)))
    assert not target.exists()
