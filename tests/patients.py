"""Patients for tests."""

from dataclasses import replace
from datetime import date
from typing import Any

from pharmacy_feeds.models import Patient

ANA = Patient("P1", "Ana", "Brook", date(1980, 1, 2), "123-45-6789")


def copy_ana(**changes: Any) -> Patient:
    """Return Ana recorded a second time, with changes."""
    return replace(ANA, **{"patient_id": "P2", **changes})
