"""The staff feed."""

from pharmacy_feeds.enums import FeedName
from pharmacy_feeds.feeds.csv_feed import CsvFeed
from pharmacy_feeds.feeds.parsing import require_text
from pharmacy_feeds.models import StaffMember


class StaffFeed(CsvFeed[StaffMember]):
    """Reads staff.csv."""

    name = FeedName.STAFF
    file_name = "staff.csv"

    def parse(self, row: dict[str, str]) -> StaffMember:
        """Return a row as a record, or raise."""
        return StaffMember(
            staff_id=require_text(row["staff_id"]),
            first_name=row["first_name"].strip(),
            last_name=row["last_name"].strip(),
        )
