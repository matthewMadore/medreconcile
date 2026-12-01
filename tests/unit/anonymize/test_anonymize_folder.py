"""Tests of anonymize_folder on the whole sample."""

import json
from pathlib import Path

from pharmacy_feeds.anonymize.anonymize_folder import anonymize_folder
from pharmacy_feeds.anonymize.anonymizer import Anonymizer
from pharmacy_feeds.anonymize.keyed_hash import KeyedHash
from pharmacy_feeds.feeds import FEEDS
from pharmacy_feeds.models import Reject
from pharmacy_feeds.sample.write_sample import write_sample
from tests.constants import HASH_KEY


def anonymize_sample(folder: Path) -> tuple[Path, Path]:
    """Return the folders before and after."""
    write_sample(folder / "feeds")
    anonymize_folder(folder / "feeds", folder / "safe", Anonymizer(KeyedHash(HASH_KEY)))
    return folder / "feeds", folder / "safe"


def test_no_identifier_survives(tmp_path: Path) -> None:
    before, after = anonymize_sample(tmp_path)
    safe = "".join(path.read_text() for path in after.iterdir())
    personal = set()
    for line in (before / "patients.ndjson").read_text().splitlines():
        record = json.loads(line)
        personal |= {record["id"], record["identifier"][0]["value"]}
        personal |= {item["value"] for item in record["telecom"]}
        personal |= {record["address"][0]["text"]}

    assert len(personal) > 200
    assert [value for value in personal if value in safe] == []


def test_the_safe_copy_can_still_be_read_and_joined(tmp_path: Path) -> None:
    before, after = anonymize_sample(tmp_path)

    for feed in FEEDS:
        counts = [
            sum(not isinstance(record, Reject) for record in feed.read(folder))
            for folder in (before, after)
        ]
        assert counts[0] == counts[1] > 0
    patients, orders = (
        [json.loads(line) for line in (after / name).read_text().splitlines()]
        for name in ("patients.ndjson", "orders.ndjson")
    )
    ids = {f"Patient/{patient['id']}" for patient in patients}
    assert {order["subject"]["reference"] for order in orders} <= ids
