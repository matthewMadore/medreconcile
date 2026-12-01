"""Running of every bad-data check on a load."""

from pharmacy_feeds.quality.queries import CHECKS
from pharmacy_feeds.types import Connection


def apply_checks(conn: Connection, load_id: int) -> None:
    """Save every issue."""
    for query in CHECKS.values():
        conn.execute(query, {"load": load_id})
