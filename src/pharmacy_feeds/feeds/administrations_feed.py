"""The administrations feed."""

from datetime import datetime
from decimal import Decimal
from typing import Any

from pharmacy_feeds.enums import AdministrationStatus, FeedName
from pharmacy_feeds.feeds.json_feed import JsonFeed
from pharmacy_feeds.feeds.parsing import parse_moment, require_text
from pharmacy_feeds.fhir.medications import find_ndc
from pharmacy_feeds.fhir.quantities import read_mg
from pharmacy_feeds.fhir.references import read_reference, split_reference
from pharmacy_feeds.fhir.resources import require_type
from pharmacy_feeds.models import Administration
from pharmacy_feeds.models.administration import GIVEN

PRACTITIONER = "Practitioner"


class AdministrationsFeed(JsonFeed[Administration]):
    """Reads FHIR MedicationAdministration resources."""

    name = FeedName.ADMINISTRATIONS
    file_name = "administrations.ndjson"

    def parse(self, row: Any) -> Administration:
        """Return a resource as a record, or raise."""
        require_type(row, "MedicationAdministration")
        status = AdministrationStatus(row["status"])
        return Administration(
            source_id=require_text(row["id"]),
            patient_id=read_reference(row["subject"], "Patient"),
            staff_id=_find_staff(row["performer"]),
            ndc=find_ndc(row),
            amount_mg=_read_amount(row, status),
            at=_find_moment(row),
            status=status,
        )


def _find_staff(performers: list[Any]) -> str:
    """Return who gave the dose, or raise if it is not a person."""
    for performer in performers:
        if split_reference(performer["actor"]["reference"])[0] == PRACTITIONER:
            return read_reference(performer["actor"], PRACTITIONER)
    raise ValueError("no practitioner gave the dose")


def _read_amount(row: Any, status: AdministrationStatus) -> Decimal | None:
    """Return the amount, which only a dose that was given must have."""
    if status not in GIVEN and "dose" not in row.get("dosage", {}):
        return None
    return read_mg(row["dosage"]["dose"])


def _find_moment(row: Any) -> datetime:
    """Return when the dose was given, or when it was started."""
    if "effectiveDateTime" in row:
        return parse_moment(row["effectiveDateTime"])
    return parse_moment(row["effectivePeriod"]["start"])
