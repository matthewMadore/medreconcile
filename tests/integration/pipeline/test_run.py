"""Tests of a whole run on the sample, in which problems are planted."""

from collections import Counter
from pathlib import Path

import pytest

from pharmacy_feeds.anonymize.keyed_hash import KeyedHash
from pharmacy_feeds.enums import Rule
from pharmacy_feeds.pipeline.run import run_pipeline
from pharmacy_feeds.repositories import LoadRepository
from pharmacy_feeds.sample.write_sample import write_sample
from pharmacy_feeds.types import Connection
from tests.constants import HASH_KEY, TODAY

ISSUES = {
    "impossible_birth_date": 1,
    "impossible_stay": 1,
    "invalid_ssn": 1,
    "not_positive": 1,
    "rejected_row": 2,
    "repeated_record": 1,
    "same_name_and_birth_date": 4,
    "shared_ssn": 6,
    "swapped_names": 2,
    "unknown_drug": 1,
    "unknown_patient": 1,
    "unknown_staff": 1,
}


def run(conn: Connection, folder: Path) -> int:
    """Run the sample and return the load."""
    write_sample(folder)
    return run_pipeline(conn, folder, KeyedHash(HASH_KEY), TODAY)


def test_run_finds_each_planted_problem_once(conn: Connection, tmp_path: Path) -> None:
    load_id = run(conn, tmp_path)

    flags = Counter(flag.rule for flag in LoadRepository(conn).find_flags(load_id))
    assert flags == {rule: 1 for rule in Rule}


def test_run_finds_the_bad_data(conn: Connection, tmp_path: Path) -> None:
    load_id = run(conn, tmp_path)

    issues = Counter(issue.kind.value for issue in LoadRepository(conn).find_issues(load_id))
    assert issues == ISSUES


def test_run_logs_everything_it_found(
    conn: Connection, tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level("INFO"):
        load_id = run(conn, tmp_path)

    assert f"load={load_id} flags={len(Rule)} issues={sum(ISSUES.values())}" in caplog.text


def test_run_keeps_loads_apart(conn: Connection, tmp_path: Path) -> None:
    loads = [run(conn, tmp_path) for _ in range(2)]

    assert LoadRepository(conn).find_latest() == loads[1]
    assert [len(LoadRepository(conn).find_flags(load)) for load in loads] == [len(Rule)] * 2


def test_run_saves_nothing_if_a_feed_is_missing(conn: Connection, tmp_path: Path) -> None:
    write_sample(tmp_path)
    (tmp_path / "cabinet.csv").unlink()

    with pytest.raises(FileNotFoundError):
        run_pipeline(conn, tmp_path, KeyedHash(HASH_KEY), TODAY)

    assert conn.execute("select * from loads").fetchall() == []
