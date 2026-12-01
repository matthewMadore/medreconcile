"""Running of every rule on a load."""

from pharmacy_feeds.rules.queries import RULES
from pharmacy_feeds.types import Connection


def apply_rules(conn: Connection, load_id: int) -> int:
    """Save every flag and return how many there are."""
    values = {"load": load_id}
    return sum(conn.execute(query, values).rowcount for query in RULES.values())
