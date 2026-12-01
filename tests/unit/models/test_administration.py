"""Tests of Administration."""

from datetime import UTC, datetime
from decimal import Decimal

import pytest

from pharmacy_feeds.enums import AdministrationStatus
from pharmacy_feeds.models import Administration

AT = datetime(2026, 11, 28, 8, tzinfo=UTC)
GIVEN = {"in-progress", "on-hold", "completed", "stopped"}


@pytest.mark.parametrize("status", AdministrationStatus)
def test_is_given(status: AdministrationStatus) -> None:
    dose = Administration("A1", "P1", "S1", "N1", Decimal(5), AT, status)

    assert dose.is_given is (status.value in GIVEN)
