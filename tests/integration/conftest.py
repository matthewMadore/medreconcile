"""A clean database for every test."""

import os
from collections.abc import Iterator
from urllib.parse import urlsplit

import psycopg
import pytest

from pharmacy_feeds.database import connect, run_migrations
from pharmacy_feeds.types import Connection

NAME = "feeds_test"


@pytest.fixture(scope="session")
def database_url() -> str:
    """Create a separate database and return its address."""
    url = os.environ["DATABASE_URL"]
    with psycopg.connect(url, autocommit=True) as conn:
        conn.execute(f"drop database if exists {NAME} with (force)")
        conn.execute(f"create database {NAME}")
    return urlsplit(url)._replace(path=f"/{NAME}").geturl()


@pytest.fixture
def conn(database_url: str) -> Iterator[Connection]:
    """Return a connection to an empty, migrated database."""
    with connect(database_url) as conn:
        conn.execute("drop schema public cascade")
        conn.execute("create schema public")
        run_migrations(conn)
        yield conn
        conn.rollback()
