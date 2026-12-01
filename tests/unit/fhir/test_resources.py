"""Tests of require_type."""

import pytest

from pharmacy_feeds.fhir.resources import require_type


def test_require_type() -> None:
    require_type({"resourceType": "Patient"}, "Patient")

    with pytest.raises(ValueError, match="another kind"):
        require_type({"resourceType": "Group"}, "Patient")
