"""Tests of anonymize_json, with the full record before and after."""

import json
from pathlib import Path

import pytest

from pharmacy_feeds.anonymize.anonymize_json import (
    anonymize_json,
    anonymize_record,
    parse_record,
)
from pharmacy_feeds.anonymize.anonymizer import Anonymizer
from pharmacy_feeds.anonymize.keyed_hash import KeyedHash
from pharmacy_feeds.catalog import UnclassifiedFieldError
from pharmacy_feeds.catalog.patients import PATIENT_PATHS
from tests.constants import HASH_KEY
from tests.helpers import read_json

DATA = Path(__file__).parent / "data"
PATIENT = read_json(DATA / "patient_input.json")


def make_anonymizer() -> Anonymizer:
    """Return an anonymizer with the test key."""
    return Anonymizer(KeyedHash(HASH_KEY))


def test_anonymize_record() -> None:
    replaced = anonymize_record(PATIENT, PATIENT_PATHS, make_anonymizer())

    assert replaced == read_json(DATA / "patient_expected.json")


def test_anonymize_record_refuses_a_new_field() -> None:
    record = {**PATIENT, "maidenName": "Cole"}

    with pytest.raises(UnclassifiedFieldError, match="maidenName"):
        anonymize_record(record, PATIENT_PATHS, make_anonymizer())


def test_anonymize_json_leaves_out_unreadable_lines(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    source, target = tmp_path / "patients.ndjson", tmp_path / "safe.ndjson"
    source.write_text(f"{json.dumps(PATIENT)}\nAna Brook 123-45-6789\n[1]\n")

    count = anonymize_json(source, target, PATIENT_PATHS, make_anonymizer())

    assert count == len(target.read_text().splitlines()) == 1
    assert "123-45-6789" not in target.read_text() + caplog.text
    assert caplog.text.count("left out an unreadable line") == 2


@pytest.mark.parametrize(
    ("line", "expected"), [('{"id": "1"}', {"id": "1"}), ("[]", None), ("not json", None)]
)
def test_parse_record(line: str, expected: object) -> None:
    assert parse_record(line) == expected
