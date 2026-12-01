"""Tests of check_for_leaks."""

import pytest

from pharmacy_feeds.anonymize.leak_check import check_for_leaks
from pharmacy_feeds.anonymize.leak_error import LeakError
from pharmacy_feeds.enums import PiiKind

KINDS = {"ssn": PiiKind.SSN, "unit": PiiKind.NONE, "note": PiiKind.FREE_TEXT}
ORIGINAL = {"ssn": "123-45-6789", "unit": "4 West", "note": "hello"}
SAFE = {"ssn": "911-22-3333", "unit": "4 West", "note": "[removed]"}


def test_safe_records_pass() -> None:
    check_for_leaks(ORIGINAL, SAFE, KINDS)


@pytest.mark.parametrize(
    "changes",
    [{"ssn": "123-45-6789"}, {"note": "hello"}, {"unit": "see 123-45-6789"}],
)
def test_leaks_are_refused_without_showing_them(changes: dict[str, str]) -> None:
    with pytest.raises(LeakError) as error:
        check_for_leaks(ORIGINAL, {**SAFE, **changes}, KINDS)
    assert "123-45" not in str(error.value)


def test_an_id_from_a_reference_is_searched_for() -> None:
    with pytest.raises(LeakError):
        check_for_leaks(
            {"subject": "Patient/P0000000001", "unit": "4 West"},
            {"subject": "Patient/QDDDOOJAOC4", "unit": "P0000000001"},
            {"subject": PiiKind.REFERENCE, "unit": PiiKind.NONE},
        )


def test_empty_values_are_not_leaks() -> None:
    check_for_leaks({**ORIGINAL, "ssn": ""}, {**SAFE, "ssn": ""}, KINDS)
