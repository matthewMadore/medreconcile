"""Tests of the official FHIR R4 examples, which are unchanged.

A drug without an NDC or an amount without milligrams cannot be matched
to a cabinet, so it must be refused and not guessed.
"""

import json
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from pharmacy_feeds.enums import AdministrationStatus, FeedName
from pharmacy_feeds.feeds import FEEDS
from pharmacy_feeds.models import Administration, Patient, Reject
from tests.helpers import read_json

DATA = Path(__file__).parent / "data" / "hl7"
READ = {
    "patient-example": Patient("example", "Peter", "Chalmers", date(1974, 12, 25), None),
    "patient-example-f001-pieter": Patient(
        "f001", "Pieter", "van de Heuvel", date(1944, 11, 17), None
    ),
    "patient-example-b": Patient("pat2", "Duck", "Donald", None, None),
    "medicationadministration0301": Administration(
        "medadmin0301",
        "pat1",
        "f007",
        "0069-2587-10",
        Decimal(500),
        datetime.fromisoformat("2015-01-15T14:30:00+01:00"),
        AdministrationStatus.IN_PROGRESS,
    ),
    "medicationadministration0303": Administration(
        "medadmin0303",
        "pat1",
        "f007",
        "0206-8862-02",
        Decimal(4500),
        datetime.fromisoformat("2015-01-15T04:30:00+01:00"),
        AdministrationStatus.ENTERED_IN_ERROR,
    ),
    "medicationadministration0310": Administration(
        "medadmin0310",
        "pat1",
        "f007",
        "76388-713-25",
        Decimal(6),
        datetime.fromisoformat("2015-01-15T22:03:00+01:00"),
        AdministrationStatus.COMPLETED,
    ),
}
REFUSED = {
    "medicationadministration0304": "the drug is RxNorm",
    "medicationadministration0306": "the drug is SNOMED",
    "medicationadministrationexample3": "nobody gave it",
    "medicationrequest0301": "the drug is SNOMED",
    "medicationrequest0310": "the dose is in tablets",
    "medicationrequest0312": "the drug is RxNorm",
    "medicationrequestexample2": "there is no dose",
}


def read_example(folder: Path, name: str) -> list[Any]:
    """Read an example as a feed of one line."""
    resource = read_json(DATA / f"{name}.json")
    feeds = {
        "Patient": FeedName.PATIENTS,
        "MedicationRequest": FeedName.ORDERS,
        "MedicationAdministration": FeedName.ADMINISTRATIONS,
    }
    feed: Any = next(feed for feed in FEEDS if feed.name is feeds[resource["resourceType"]])
    (folder / feed.file_name).write_text(json.dumps(resource) + "\n")
    return list(feed.read(folder))


def test_every_example_is_used() -> None:
    assert {path.stem for path in DATA.glob("*.json")} == {*READ, *REFUSED}


@pytest.mark.parametrize("name", READ)
def test_read_example(tmp_path: Path, name: str) -> None:
    assert read_example(tmp_path, name) == [READ[name]]


@pytest.mark.parametrize("name", REFUSED)
def test_refuse_example(tmp_path: Path, name: str) -> None:
    (found,) = read_example(tmp_path, name)

    assert isinstance(found, Reject)
