"""Tests of LoadRepository."""

from datetime import UTC, datetime

from pharmacy_feeds.enums import FeedName, IssueKind, Rule
from pharmacy_feeds.models import FeedStatus, Flag, Issue
from pharmacy_feeds.repositories import LoadRepository
from pharmacy_feeds.types import Connection

AT = datetime(2026, 11, 28, 8, tzinfo=UTC)
FLAG = Flag(
    "no_order:R1", Rule.NO_ORDER, "SA", "PA", "4 West", "N1", AT, "removed without an order"
)


def test_start_and_finish(conn: Connection) -> None:
    loads = LoadRepository(conn)

    load_id = loads.start()
    assert loads.find_latest() is None

    loads.finish(load_id)
    assert loads.find_latest() == load_id


def test_find_flags(conn: Connection) -> None:
    loads = LoadRepository(conn)
    ids = [loads.start(), loads.start()]
    conn.execute(
        """insert into flags
               (load_id, key, rule, staff_token, patient_token, unit, ndc, at, detail)
           values (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
        (ids[0], *vars(FLAG).values()),
    )

    assert [loads.find_flags(load_id) for load_id in ids] == [[FLAG], []]


def test_find_issues(conn: Connection) -> None:
    loads = LoadRepository(conn)
    load_id = loads.start()
    conn.execute(
        """insert into issues (load_id, kind, feed, record_token, detail)
           values (%s, 'shared_ssn', 'patients', 'PA', 'shared')""",
        (load_id,),
    )

    assert loads.find_issues(load_id) == [
        Issue(IssueKind.SHARED_SSN, FeedName.PATIENTS, "PA", "shared")
    ]


def test_find_feed_status(conn: Connection) -> None:
    loads = LoadRepository(conn)
    load_id = loads.start()
    conn.execute("insert into feed_status values (%s, 'orders', 8, 1, %s)", (load_id, AT))

    assert loads.find_feed_status(load_id) == [FeedStatus(FeedName.ORDERS, 8, 1, AT)]
