"""Tests of Anonymizer."""

import re
from datetime import date, datetime

import pytest

from pharmacy_feeds.anonymize.anonymizer import Anonymizer, generalize_zip
from pharmacy_feeds.anonymize.fake_names import FIRST_NAMES, LAST_NAMES
from pharmacy_feeds.anonymize.keyed_hash import KeyedHash
from pharmacy_feeds.enums import PiiKind
from tests.constants import HASH_KEY

PERSON = "P0000000001"


@pytest.fixture
def anonymizer() -> Anonymizer:
    """Return an anonymizer with the test key."""
    return Anonymizer(KeyedHash(HASH_KEY))


@pytest.mark.parametrize(
    ("kind", "value", "pattern"),
    [
        (PiiKind.NONE, "4 West", r"4 West"),
        (PiiKind.IDENTIFIER, "P0000000001", r"[A-Z2-7]{11}"),
        (PiiKind.REFERENCE, "Patient/P0000000001", r"Patient/[A-Z2-7]{11}"),
        (PiiKind.REFERENCE, "https://mercy.org/Patient/P0000000001", r"Patient/[A-Z2-7]{11}"),
        (PiiKind.REFERENCE, "P0000000001", r"[A-Z2-7]{11}"),
        (PiiKind.FIRST_NAME, "Ana", "|".join(FIRST_NAMES)),
        (PiiKind.LAST_NAME, "Brook", "|".join(LAST_NAMES)),
        (PiiKind.SSN, "123-45-6789", r"9\d{2}-\d{2}-\d{4}"),
        (PiiKind.EMAIL, "ana@gmail.com", r"u[a-z2-7]{16}@gmail\.com"),
        (PiiKind.EMAIL, "ana@small-clinic.org", r"u[a-z2-7]{16}@example\.com"),
        (PiiKind.PHONE, "503-867-5309", r"555-555-01\d{2}"),
        (PiiKind.ZIP_CODE, "97201", "97200"),
        (PiiKind.FREE_TEXT, "Ana prefers mornings", r"\[removed\]"),
        (PiiKind.BIRTH_DATE, "not a date", r"\[removed\]"),
        (PiiKind.MOMENT, "yesterday", r"\[removed\]"),
    ],
)
def test_replace(anonymizer: Anonymizer, kind: PiiKind, value: str, pattern: str) -> None:
    replaced = anonymizer.replace(kind, value, PERSON)

    assert re.fullmatch(pattern, replaced)
    assert anonymizer.replace(kind, value, PERSON) == replaced


def test_replace_keeps_references_and_ids_joined(anonymizer: Anonymizer) -> None:
    identifier = anonymizer.replace(PiiKind.IDENTIFIER, PERSON, PERSON)

    reference = anonymizer.replace(PiiKind.REFERENCE, f"Patient/{PERSON}", PERSON)

    assert reference == f"Patient/{identifier}"


def test_replace_refuses_a_reference_to_an_unknown_type(anonymizer: Anonymizer) -> None:
    with pytest.raises(ValueError, match="unknown type"):
        anonymizer.replace(PiiKind.REFERENCE, f"Ana Brook/{PERSON}", PERSON)


@pytest.mark.parametrize("kind", PiiKind)
def test_replace_keeps_empty_values(anonymizer: Anonymizer, kind: PiiKind) -> None:
    assert anonymizer.replace(kind, " ", PERSON) == " "


@pytest.mark.parametrize("kind", [PiiKind.FIRST_NAME, PiiKind.LAST_NAME])
def test_a_name_is_never_replaced_with_itself(anonymizer: Anonymizer, kind: PiiKind) -> None:
    names = FIRST_NAMES if kind is PiiKind.FIRST_NAME else LAST_NAMES

    assert [name for name in names if anonymizer.replace(kind, name, PERSON) == name] == []


def test_birth_dates_move_by_person(anonymizer: Anonymizer) -> None:
    moved = [
        date.fromisoformat(anonymizer.replace(PiiKind.BIRTH_DATE, "1980-01-02", f"P{number}"))
        for number in range(50)
    ]
    days = [(value - date(1980, 1, 2)).days for value in moved]

    assert len(set(days)) > 10
    assert all(1 <= abs(value) <= 180 for value in days)


def test_moments_move_together(anonymizer: Anonymizer) -> None:
    before = ["2026-11-28T08:00:00+00:00", "2026-11-28T08:20:00+00:00"]
    first, second = (
        datetime.fromisoformat(anonymizer.replace(PiiKind.MOMENT, value, person))
        for value, person in zip(before, ("P1", "P2"), strict=True)
    )

    assert (second - first).total_seconds() == 20 * 60
    assert first.isoformat() not in before


def test_short_identifiers_are_refused(anonymizer: Anonymizer) -> None:
    with pytest.raises(ValueError):
        anonymizer.replace(PiiKind.IDENTIFIER, "P000000001", PERSON)


def test_identifiers_do_not_collide(anonymizer: Anonymizer) -> None:
    values = [anonymizer.replace(PiiKind.IDENTIFIER, f"P{n:010}", "") for n in range(20_000)]

    assert len(set(values)) == len(values)


@pytest.mark.parametrize(
    ("value", "expected"),
    [("97201", "97200"), ("03601", "00000"), ("97201-1234", "9720000000")],
)
def test_generalize_zip(value: str, expected: str) -> None:
    assert generalize_zip(value) == expected
