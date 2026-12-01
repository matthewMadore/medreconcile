"""Tests of classify."""

import pytest

from pharmacy_feeds.catalog import UnclassifiedFieldError, classify
from pharmacy_feeds.enums import PiiKind


def test_classify() -> None:
    catalog = {"unit": PiiKind.NONE, "ssn": PiiKind.SSN}

    assert classify(["ssn"], catalog) == {"ssn": PiiKind.SSN}


def test_unknown_fields_are_named() -> None:
    with pytest.raises(UnclassifiedFieldError, match="a, b"):
        classify(["b", "a"], {})
