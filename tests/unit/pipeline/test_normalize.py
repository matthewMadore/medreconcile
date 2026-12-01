"""Tests of normalizing."""

import pytest

from pharmacy_feeds.pipeline.normalize import normalize_digits, normalize_text


@pytest.mark.parametrize(
    ("value", "expected"),
    [("José O'Neil-Smith", "joseoneilsmith"), (" ANA ", "ana"), ("", "")],
)
def test_normalize_text(value: str, expected: str) -> None:
    assert normalize_text(value) == expected


def test_normalize_digits() -> None:
    assert normalize_digits("123-45 6789") == "123456789"
