"""Tests of database helpers."""

import pytest

from pharmacy_feeds.database import MIGRATIONS, require_row, run_migrations
from pharmacy_feeds.types import Connection


def test_run_migrations_twice(conn: Connection) -> None:
    run_migrations(conn)

    rows = conn.execute("select name from migrations order by name").fetchall()
    assert [row["name"] for row in rows] == sorted(path.name for path in MIGRATIONS.glob("*.sql"))


def test_require_row() -> None:
    assert require_row({"id": 1}) == {"id": 1}
    with pytest.raises(LookupError):
        require_row(None)
