"""Tests of references."""

import pytest

from pharmacy_feeds.fhir.references import read_reference, split_reference


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("Patient/P1", ("Patient", "P1")),
        ("https://example.com/fhir/Patient/P1", ("Patient", "P1")),
        ("Patient/P1/_history/2", ("Patient", "P1")),
        ("P1", ("", "P1")),
        ("Patient/", ("Patient", "")),
    ],
)
def test_split_reference(value: str, expected: tuple[str, str]) -> None:
    assert split_reference(value) == expected


def test_read_reference() -> None:
    assert read_reference({"reference": "Patient/P1"}, "Patient") == "P1"


@pytest.mark.parametrize("value", ["Group/P1", "P1", "Patient/", ""])
def test_read_reference_refuses(value: str) -> None:
    with pytest.raises(ValueError):
        read_reference({"reference": value}, "Patient")
