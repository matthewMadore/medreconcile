"""Database access for loads and their results."""

from pharmacy_feeds.database import require_row
from pharmacy_feeds.enums import FeedName, IssueKind, Rule
from pharmacy_feeds.models import FeedStatus, Flag, Issue
from pharmacy_feeds.types import Connection


class LoadRepository:
    """Reads and writes loads."""

    def __init__(self, conn: Connection) -> None:
        """Set the connection."""
        self._conn = conn

    def start(self) -> int:
        """Create a load and return its ID."""
        query = "insert into loads default values returning id"
        return int(require_row(self._conn.execute(query).fetchone())["id"])

    def finish(self, load_id: int) -> None:
        """Record that a load is complete."""
        self._conn.execute("update loads set finished_at = now() where id = %s", (load_id,))

    def find_latest(self) -> int | None:
        """Return the newest finished load, if there is one."""
        query = "select max(id) as id from loads where finished_at is not null"
        latest: int | None = require_row(self._conn.execute(query).fetchone())["id"]
        return latest

    def find_feed_status(self, load_id: int) -> list[FeedStatus]:
        """Return how complete and fresh each feed was."""
        rows = self._conn.execute(
            """select feed, rows, rejected, newest_at from feed_status
               where load_id = %s order by 1""",
            (load_id,),
        )
        return [FeedStatus(**{**row, "feed": FeedName(row["feed"])}) for row in rows]

    def find_flags(self, load_id: int) -> list[Flag]:
        """Return every flag, the newest first."""
        rows = self._conn.execute(
            """select key, rule, staff_token, patient_token, unit, ndc, at, detail
               from flags where load_id = %s order by at desc, key""",
            (load_id,),
        )
        return [Flag(**{**row, "rule": Rule(row["rule"])}) for row in rows]

    def find_issues(self, load_id: int) -> list[Issue]:
        """Return the bad data."""
        rows = self._conn.execute(
            """select kind, feed, record_token, detail from issues where load_id = %s
               order by kind, feed, record_token""",
            (load_id,),
        )
        return [
            Issue(
                IssueKind(row["kind"]), FeedName(row["feed"]), row["record_token"], row["detail"]
            )
            for row in rows
        ]
