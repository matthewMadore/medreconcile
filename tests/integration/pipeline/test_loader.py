"""Tests of the loader."""

from datetime import date
from pathlib import Path

import pytest

from pharmacy_feeds.anonymize.keyed_hash import KeyedHash
from pharmacy_feeds.enums import FeedName
from pharmacy_feeds.pipeline.loader import Loader, is_possible_birth_date
from pharmacy_feeds.pipeline.tokenizer import Tokenizer
from pharmacy_feeds.repositories import LoadRepository
from pharmacy_feeds.types import Connection
from tests.constants import HASH_KEY, TODAY
from tests.helpers import read_json, write_feeds

DAY = read_json(Path(__file__).parent / "data" / "day.json")
ROWS = {
    "drugs": 2,
    "staff": 8,
    "patients": 1,
    "encounters": 1,
    "orders": 1,
    "administrations": 2,
    "cabinet_events": 2,
}
PERSONAL = ["Brook", "Ana", "Hale", "6001", "P0000000001", "S0000000001", "1980"]


def test_load(conn: Connection, tmp_path: Path) -> None:
    load_id = LoadRepository(conn).start()

    Loader(conn, Tokenizer(KeyedHash(HASH_KEY)), TODAY).load(write_feeds(tmp_path, DAY), load_id)

    status = {
        item.feed.value: item.rows for item in LoadRepository(conn).find_feed_status(load_id)
    }
    assert status == ROWS
    assert {feed: _count(conn, feed) for feed in ROWS} == ROWS


def test_load_keeps_no_personal_values(conn: Connection, tmp_path: Path) -> None:
    load_id = LoadRepository(conn).start()

    Loader(conn, Tokenizer(KeyedHash(HASH_KEY)), TODAY).load(write_feeds(tmp_path, DAY), load_id)

    text = " ".join(
        str(row) for feed in FeedName for row in conn.execute(f"select * from {feed}").fetchall()
    )
    assert [value for value in PERSONAL if value in text] == []


def test_load_uses_the_feed_that_is_furthest_behind(conn: Connection, tmp_path: Path) -> None:
    feeds = {**DAY, "administrations": DAY["administrations"][:1]}
    load_id = LoadRepository(conn).start()

    Loader(conn, Tokenizer(KeyedHash(HASH_KEY)), TODAY).load(write_feeds(tmp_path, feeds), load_id)

    row = conn.execute("select newest_at from loads where id = %s", (load_id,)).fetchone()
    assert row and row["newest_at"].isoformat() == "2026-11-28T08:10:00+00:00"


@pytest.mark.parametrize(
    ("birth_date", "expected"),
    [
        (None, False),
        (date(1905, 12, 31), False),
        (date(1906, 1, 1), True),
        (date(2026, 11, 29), True),
        (date(2026, 11, 30), False),
    ],
)
def test_is_possible_birth_date(birth_date: date | None, expected: bool) -> None:
    assert is_possible_birth_date(birth_date, TODAY) is expected


def _count(conn: Connection, table: str) -> int:
    """Return the rows of a table."""
    row = conn.execute(f"select count(*) as n from {table}").fetchone()
    assert row
    return int(row["n"])
