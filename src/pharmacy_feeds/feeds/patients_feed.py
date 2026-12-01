"""The patients feed."""

import re
from datetime import date
from typing import Any

from pharmacy_feeds.enums import FeedName
from pharmacy_feeds.feeds.json_feed import JsonFeed
from pharmacy_feeds.feeds.parsing import parse_optional_date, require_text
from pharmacy_feeds.fhir.resources import require_type
from pharmacy_feeds.fhir.systems import US_SSN
from pharmacy_feeds.models import Patient

PARTIAL_DATE = re.compile(r"\d{4}(-\d{2})?")
OFFICIAL = "official"


class PatientsFeed(JsonFeed[Patient]):
    """Reads FHIR Patient resources from patients.ndjson."""

    name = FeedName.PATIENTS
    file_name = "patients.ndjson"

    def parse(self, row: Any) -> Patient:
        """Return a resource as a record, or raise."""
        require_type(row, "Patient")
        name = _find_name(row["name"])
        return Patient(
            patient_id=require_text(row["id"]),
            first_name=name["given"][0].strip(),
            last_name=name["family"].strip(),
            birth_date=_parse_birth_date(row.get("birthDate")),
            ssn=_find_value(row.get("identifier", []), US_SSN),
        )


def _find_name(names: list[Any]) -> Any:
    """Return the official name, or the first one."""
    official = [name for name in names if name.get("use") == OFFICIAL]
    return (official or names)[0]


def _parse_birth_date(value: str | None) -> date | None:
    """Return the date, or None if only the year or month is known."""
    if value and PARTIAL_DATE.fullmatch(value):
        return None
    return parse_optional_date(value)


def _find_value(items: list[dict[str, str]], system: str) -> str | None:
    """Return the value of one system, if it is there."""
    values = [item.get("value", "").strip() for item in items if item.get("system") == system]
    return values[0] or None if values else None
