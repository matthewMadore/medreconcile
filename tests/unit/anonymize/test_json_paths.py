"""Tests of JSON paths."""

import pytest

from pharmacy_feeds.anonymize.json_paths import flatten, transform

RECORD = {
    "id": "P1",
    "name": [{"given": ["Ana", "May"]}],
    "telecom": [{"system": "email", "value": "a@b.c"}],
    "none": None,
}


def test_flatten() -> None:
    assert flatten(RECORD) == {
        "id": "P1",
        "name[0].given[0]": "Ana",
        "name[0].given[1]": "May",
        "telecom[0].system": "email",
        "telecom[0].value": "a@b.c",
    }


def test_transform() -> None:
    paths = []

    def change(position: str, path: str, value: str) -> str:
        """Record the path and return capitals."""
        paths.append(path)
        return value.upper()

    assert transform(RECORD, change) == {
        "id": "P1",
        "name": [{"given": ["ANA", "MAY"]}],
        "telecom": [{"system": "EMAIL", "value": "A@B.C"}],
        "none": None,
    }
    assert paths == [
        "id",
        "name[].given[]",
        "name[].given[]",
        "telecom[email].system",
        "telecom[email].value",
    ]


def test_numbers_and_booleans_are_kept() -> None:
    record = {"dose": 2.5, "asNeeded": True}

    assert flatten(record) == {"dose": "2.5", "asNeeded": "true"}
    assert transform(record, lambda position, path, value: value) == record


def test_a_number_that_must_be_replaced_is_refused() -> None:
    with pytest.raises(ValueError, match="age"):
        transform({"age": 91}, lambda position, path, value: "[removed]")
