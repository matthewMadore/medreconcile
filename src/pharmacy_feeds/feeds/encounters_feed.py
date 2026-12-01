"""The encounters feed."""

from pharmacy_feeds.enums import FeedName
from pharmacy_feeds.feeds.csv_feed import CsvFeed
from pharmacy_feeds.feeds.parsing import parse_moment, parse_optional_moment, require_text
from pharmacy_feeds.models import Encounter


class EncountersFeed(CsvFeed[Encounter]):
    """Reads encounters.csv."""

    name = FeedName.ENCOUNTERS
    file_name = "encounters.csv"

    def parse(self, row: dict[str, str]) -> Encounter:
        """Return a row as a record, or raise."""
        return Encounter(
            source_id=require_text(row["encounter_id"]),
            patient_id=require_text(row["patient_id"]),
            unit=require_text(row["unit"]),
            admitted_at=parse_moment(row["admitted_at"]),
            discharged_at=parse_optional_moment(row["discharged_at"]),
        )
