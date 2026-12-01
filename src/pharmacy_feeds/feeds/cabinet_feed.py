"""The cabinet feed."""

from pharmacy_feeds.enums import CabinetAction, FeedName
from pharmacy_feeds.feeds.csv_feed import CsvFeed
from pharmacy_feeds.feeds.parsing import parse_amount, parse_moment, require_text
from pharmacy_feeds.models import CabinetEvent


class CabinetFeed(CsvFeed[CabinetEvent]):
    """Reads cabinet.csv."""

    name = FeedName.CABINET_EVENTS
    file_name = "cabinet.csv"

    def parse(self, row: dict[str, str]) -> CabinetEvent:
        """Return a row as a record, or raise."""
        return CabinetEvent(
            source_id=require_text(row["event_id"]),
            patient_id=require_text(row["patient_id"]),
            staff_id=require_text(row["staff_id"]),
            unit=require_text(row["unit"]),
            ndc=require_text(row["ndc"]),
            action=CabinetAction(row["action"]),
            amount_mg=parse_amount(row["amount_mg"]),
            at=parse_moment(row["at"]),
            witness_id=row["witness_id"].strip() or None,
        )
