"""Tests of every feed: each row and the record expected."""

from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from pharmacy_feeds.enums import (
    AdministrationStatus,
    CabinetAction,
    FeedName,
    OrderIntent,
    OrderStatus,
)
from pharmacy_feeds.feeds import FEEDS
from pharmacy_feeds.fhir.systems import NDC, UCUM, US_SSN
from pharmacy_feeds.models import (
    Administration,
    CabinetEvent,
    Drug,
    Encounter,
    Order,
    Patient,
    Reject,
    StaffMember,
)
from tests.helpers import write_feeds

AT = "2026-11-28T08:00:00+00:00"
MOMENT = datetime(2026, 11, 28, 8, tzinfo=UTC)
LATER, LATER_MOMENT = "2026-11-28T19:00:00+00:00", datetime(2026, 11, 28, 19, tzinfo=UTC)


def make_mg(value: float) -> dict[str, Any]:
    """Return milligrams as a FHIR Quantity."""
    return {"value": value, "unit": "mg", "system": UCUM, "code": "mg"}


ROWS: dict[str, tuple[dict[str, Any], Any]] = {
    "drugs": (
        {"ndc": "N1", "name": "Morphine 10 mg", "is_controlled": "yes"},
        Drug("N1", "Morphine 10 mg", True),
    ),
    "staff": (
        {"staff_id": "S1", "first_name": " Dev ", "last_name": "Hale"},
        StaffMember("S1", "Dev", "Hale"),
    ),
    "patients": (
        {
            "resourceType": "Patient",
            "id": "P1",
            "identifier": [{"system": US_SSN, "value": "123-45-6789"}],
            "name": [{"family": "Brook", "given": ["Ana"]}],
            "birthDate": "1980-01-02",
            "telecom": [{"system": "phone", "value": "503-555-0100"}],
            "address": [{"postalCode": "97201"}],
        },
        Patient("P1", "Ana", "Brook", date(1980, 1, 2), "123-45-6789"),
    ),
    "encounters": (
        {
            "encounter_id": "E1",
            "patient_id": "P1",
            "unit": "4 West",
            "admitted_at": AT,
            "discharged_at": "",
        },
        Encounter("E1", "P1", "4 West", MOMENT, None),
    ),
    "orders": (
        {
            "resourceType": "MedicationRequest",
            "id": "O1",
            "status": "active",
            "intent": "order",
            "medicationCodeableConcept": {"coding": [{"system": NDC, "code": "N1"}]},
            "subject": {"reference": "Patient/P1"},
            "dosageInstruction": [
                {
                    "timing": {
                        "repeat": {
                            "boundsPeriod": {"start": AT, "end": LATER},
                            "frequency": 1,
                            "period": 4,
                            "periodUnit": "h",
                        }
                    },
                    "asNeededBoolean": False,
                    "doseAndRate": [{"doseQuantity": make_mg(5)}],
                }
            ],
        },
        Order(
            "O1",
            "P1",
            "N1",
            Decimal(5),
            MOMENT,
            LATER_MOMENT,
            OrderStatus.ACTIVE,
            OrderIntent.ORDER,
            False,
        ),
    ),
    "administrations": (
        {
            "resourceType": "MedicationAdministration",
            "id": "A1",
            "status": "completed",
            "medicationCodeableConcept": {"coding": [{"system": NDC, "code": "N1"}]},
            "subject": {"reference": "Patient/P1"},
            "effectiveDateTime": AT,
            "performer": [{"actor": {"reference": "Practitioner/S1"}}],
            "dosage": {"dose": make_mg(2.5)},
        },
        Administration(
            "A1", "P1", "S1", "N1", Decimal("2.5"), MOMENT, AdministrationStatus.COMPLETED
        ),
    ),
    "cabinet_events": (
        {
            "event_id": "C1",
            "patient_id": "P1",
            "staff_id": "S1",
            "unit": "4 West",
            "ndc": "N1",
            "action": "waste",
            "amount_mg": "5",
            "at": AT,
            "witness_id": "S2",
        },
        CabinetEvent(
            "C1", "P1", "S1", "4 West", "N1", CabinetAction.WASTE, Decimal(5), MOMENT, "S2"
        ),
    ),
}
BROKEN: dict[str, dict[str, Any]] = {
    "drugs": {"is_controlled": "maybe"},
    "staff": {"staff_id": ""},
    "patients": {"name": []},
    "encounters": {"admitted_at": "never"},
    "orders": {"status": "maybe"},
    "administrations": {"subject": None},
    "cabinet_events": {"action": "steal"},
}
ERRORS = {
    "drugs": "KeyError",
    "patients": "IndexError",
    "administrations": "TypeError",
}


def test_every_feed_is_covered() -> None:
    assert [feed.name for feed in FEEDS] == list(FeedName)
    assert set(ROWS) == set(BROKEN) == set(FeedName)


@pytest.mark.parametrize("feed", FEEDS, ids=lambda feed: feed.name)
def test_read(tmp_path: Path, feed: Any) -> None:
    row, expected = ROWS[feed.name]

    found = list(feed.read(write_feeds(tmp_path, {feed.name: [row]})))

    assert found == [expected]
    assert found[0].key == (row.get("id") or row[next(iter(row))])


@pytest.mark.parametrize("feed", FEEDS, ids=lambda feed: feed.name)
def test_read_sets_bad_rows_aside(tmp_path: Path, feed: Any) -> None:
    good, expected = ROWS[feed.name]
    bad = {**good, **BROKEN[feed.name]}
    first_line = 2 if feed.file_name.endswith(".csv") else 1

    found = list(feed.read(write_feeds(tmp_path, {feed.name: [bad, good]})))

    error = ERRORS.get(feed.name, "ValueError")
    assert found == [Reject(feed.name, first_line, error), expected]


def test_read_rejects_a_line_that_is_not_json(tmp_path: Path) -> None:
    feed = next(feed for feed in FEEDS if feed.name is FeedName.ORDERS)
    write_feeds(tmp_path, {})
    (tmp_path / feed.file_name).write_text('not json\n[]\n"text"\n')

    assert [item.reason for item in feed.read(tmp_path)] == ["TypeError"] * 3
