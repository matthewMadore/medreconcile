"""The orders feed."""

from decimal import Decimal
from typing import Any

from pharmacy_feeds.enums import FeedName, OrderIntent, OrderStatus
from pharmacy_feeds.feeds.json_feed import JsonFeed
from pharmacy_feeds.feeds.parsing import parse_moment, parse_optional_moment, require_text
from pharmacy_feeds.fhir.medications import find_ndc
from pharmacy_feeds.fhir.quantities import read_mg
from pharmacy_feeds.fhir.references import read_reference
from pharmacy_feeds.fhir.resources import require_type
from pharmacy_feeds.models import Order


class OrdersFeed(JsonFeed[Order]):
    """Reads FHIR MedicationRequest resources from orders.ndjson."""

    name = FeedName.ORDERS
    file_name = "orders.ndjson"

    def parse(self, row: Any) -> Order:
        """Return a resource as a record, or raise.

        An order with several instructions, such as a dose that gets
        smaller, is refused rather than read wrongly.
        """
        require_type(row, "MedicationRequest")
        (instruction,) = row["dosageInstruction"]
        bounds = instruction.get("timing", {}).get("repeat", {}).get("boundsPeriod", {})
        return Order(
            source_id=require_text(row["id"]),
            patient_id=read_reference(row["subject"], "Patient"),
            ndc=find_ndc(row),
            dose_mg=_read_dose(instruction),
            starts_at=parse_moment(bounds["start"] if "start" in bounds else row["authoredOn"]),
            ends_at=parse_optional_moment(bounds.get("end")),
            status=OrderStatus(row["status"]),
            intent=OrderIntent(row["intent"]),
            is_prohibition=row.get("doNotPerform", False) is True,
        )


def _read_dose(instruction: Any) -> Decimal:
    """Return the dose, or the largest one of a range."""
    dose = instruction["doseAndRate"][0]
    return read_mg(dose["doseRange"]["high"] if "doseRange" in dose else dose["doseQuantity"])
