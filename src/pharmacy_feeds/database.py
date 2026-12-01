"""Database connections and migrations."""

import os
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

from pharmacy_feeds.types import Connection, Row

MIGRATIONS = Path(__file__).parent / "migrations"


def connect(url: str | None = None) -> Connection:
    """Open a connection that returns rows as dictionaries."""
    return psycopg.connect(url or os.environ["DATABASE_URL"], row_factory=dict_row)


def require_row(row: Row | None) -> Row:
    """Return the row, or raise if there is none."""
    if row is None:
        raise LookupError("expected one row")
    return row


def run_migrations(conn: Connection) -> None:
    """Apply pending migrations in order."""
    conn.execute("create table if not exists migrations (name text primary key)")
    done = {row["name"] for row in conn.execute("select name from migrations")}
    for path in sorted(MIGRATIONS.glob("*.sql")):
        if path.name not in done:
            conn.execute(path.read_bytes())
            conn.execute("insert into migrations values (%s)", (path.name,))
    conn.commit()
