"""Tests of make_report on the sample."""

from pathlib import Path

from pharmacy_feeds.anonymize.keyed_hash import KeyedHash
from pharmacy_feeds.enums import FeedName, Rule
from pharmacy_feeds.pipeline.run import run_pipeline
from pharmacy_feeds.report import make_report
from pharmacy_feeds.sample.write_sample import write_sample
from pharmacy_feeds.types import Connection
from tests.constants import HASH_KEY, TODAY

PERSONAL = ["Brook", "Abbot", "@gmail.com", "P0000000", "S0000000"]


def report_sample(conn: Connection, folder: Path) -> str:
    """Load the sample and return its report."""
    write_sample(folder)
    run_pipeline(conn, folder, KeyedHash(HASH_KEY), TODAY)
    return make_report(conn)


def test_make_report(conn: Connection, tmp_path: Path) -> None:
    report = report_sample(conn, tmp_path)

    assert f"DOES NOT ADD UP ({len(Rule)})" in report
    assert "removed 10 mg, given 5 mg, returned or wasted 0 mg" in report
    assert "shared_ssn                   6" in report
    for name in [*Rule, *FeedName]:
        assert f"  {name}" in report


def test_make_report_shows_no_personal_values(conn: Connection, tmp_path: Path) -> None:
    report = report_sample(conn, tmp_path)

    assert [value for value in PERSONAL if value in report] == []


def test_make_report_without_a_load(conn: Connection) -> None:
    assert make_report(conn) == "Nothing has been loaded yet."
