"""Tests of what FHIR allows to be different or missing."""

import json
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from pharmacy_feeds.enums import AdministrationStatus
from pharmacy_feeds.feeds.administrations_feed import AdministrationsFeed
from pharmacy_feeds.feeds.orders_feed import OrdersFeed
from pharmacy_feeds.feeds.patients_feed import PatientsFeed
from pharmacy_feeds.models import Administration
from tests.unit.feeds.test_feeds import AT, LATER, MOMENT, ROWS

PATIENT, ORDER, DOSE = (
    json.loads(json.dumps(ROWS[name][0]), parse_float=Decimal)
    for name in ("patients", "orders", "administrations")
)
INSTRUCTION = ORDER["dosageInstruction"][0]
MG = {"system": "http://unitsofmeasure.org", "code": "mg"}


def without(row: dict[str, Any], *names: str) -> dict[str, Any]:
    """Return a resource without some of its elements."""
    return {name: value for name, value in row.items() if name not in names}


def make_order(**changes: Any) -> dict[str, Any]:
    """Return an order with another instruction."""
    return {**ORDER, "dosageInstruction": [{**INSTRUCTION, **changes}]}


def test_a_patient_may_have_little() -> None:
    patient = PatientsFeed().parse(without(PATIENT, "identifier", "birthDate"))

    assert (patient.ssn, patient.birth_date) == (None, None)


def test_a_patient_is_known_by_the_official_name() -> None:
    nickname = {"use": "nickname", "family": "B", "given": ["Annie"]}
    official = {"use": "official", "family": "Brook", "given": ["Ana"]}

    patient = PatientsFeed().parse({**PATIENT, "name": [nickname, official]})

    assert patient.first_name == "Ana"


@pytest.mark.parametrize("value", ["1980", "1980-01"])
def test_a_birth_date_may_be_partial(value: str) -> None:
    assert PatientsFeed().parse({**PATIENT, "birthDate": value}).birth_date is None


def test_a_birth_date_must_be_a_date() -> None:
    with pytest.raises(ValueError):
        PatientsFeed().parse({**PATIENT, "birthDate": "long ago"})


def test_an_order_may_be_without_timing() -> None:
    order = OrdersFeed().parse({**make_order(timing={}), "authoredOn": LATER})

    assert order.ends_at is None
    assert order.starts_at == datetime(2026, 11, 28, 19, tzinfo=UTC)


def test_an_order_uses_the_most_of_a_range() -> None:
    dose = {"doseRange": {"low": {"value": 5, **MG}, "high": {"value": 10, **MG}}}

    assert OrdersFeed().parse(make_order(doseAndRate=[dose])).dose_mg == Decimal(10)


def test_an_order_may_be_a_prohibition() -> None:
    assert OrdersFeed().parse({**ORDER, "doNotPerform": True}).is_prohibition


@pytest.mark.parametrize("count", [0, 2])
def test_an_order_with_several_instructions_is_refused(count: int) -> None:
    with pytest.raises(ValueError):
        OrdersFeed().parse({**ORDER, "dosageInstruction": [INSTRUCTION] * count})


def test_a_dose_that_was_not_done_may_be_without_an_amount() -> None:
    dose = AdministrationsFeed().parse({**without(DOSE, "dosage"), "status": "not-done"})

    assert dose.amount_mg is None
    assert dose.status is AdministrationStatus.NOT_DONE


def test_a_dose_that_was_given_needs_an_amount() -> None:
    with pytest.raises(KeyError):
        AdministrationsFeed().parse(without(DOSE, "dosage"))


def test_a_dose_may_have_a_period() -> None:
    dose = {**without(DOSE, "effectiveDateTime"), "effectivePeriod": {"start": AT, "end": LATER}}

    assert AdministrationsFeed().parse(dose).at == MOMENT


def test_a_dose_is_given_by_the_first_practitioner() -> None:
    actors = [{"actor": {"reference": name}} for name in ("Device/D1", "Practitioner/S2")]

    assert AdministrationsFeed().parse({**DOSE, "performer": actors}).staff_id == "S2"


@pytest.mark.parametrize("performer", [[], [{"actor": {"reference": "Device/D1"}}]])
def test_a_dose_without_a_practitioner_is_refused(performer: list[Any]) -> None:
    with pytest.raises(ValueError, match="no practitioner"):
        AdministrationsFeed().parse({**DOSE, "performer": performer})


@pytest.mark.parametrize(
    ("feed", "row"),
    [(PatientsFeed(), PATIENT), (OrdersFeed(), ORDER), (AdministrationsFeed(), DOSE)],
    ids=["patient", "order", "dose"],
)
def test_another_resource_is_refused(feed: Any, row: dict[str, Any]) -> None:
    with pytest.raises(ValueError, match="another kind"):
        feed.parse({**row, "resourceType": "Group"})


def test_decimals_are_exact(tmp_path: Path) -> None:
    feed = AdministrationsFeed()
    text = json.dumps(ROWS[feed.name][0]).replace("2.5", "0.1")
    (tmp_path / feed.file_name).write_text(text + "\n")

    (dose,) = feed.read(tmp_path)

    assert isinstance(dose, Administration)
    assert dose.amount_mg == Decimal("0.1")
