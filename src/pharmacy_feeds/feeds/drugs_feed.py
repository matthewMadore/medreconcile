"""The drugs feed."""

from pharmacy_feeds.enums import FeedName
from pharmacy_feeds.feeds.csv_feed import CsvFeed
from pharmacy_feeds.feeds.parsing import require_text
from pharmacy_feeds.models import Drug


class DrugsFeed(CsvFeed[Drug]):
    """Reads drugs.csv."""

    name = FeedName.DRUGS
    file_name = "drugs.csv"

    def parse(self, row: dict[str, str]) -> Drug:
        """Return a row as a record, or raise."""
        return Drug(
            ndc=require_text(row["ndc"]),
            name=require_text(row["name"]),
            is_controlled={"yes": True, "no": False}[row["is_controlled"]],
        )
