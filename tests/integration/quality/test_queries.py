"""Tests of the bad-data checks, with the full feeds and issues."""

from pathlib import Path
from typing import Any

import pytest

from pharmacy_feeds.anonymize.keyed_hash import KeyedHash
from pharmacy_feeds.enums import FeedName, IssueKind
from pharmacy_feeds.pipeline.loader import Loader
from pharmacy_feeds.pipeline.tokenizer import Tokenizer
from pharmacy_feeds.quality.apply_checks import apply_checks
from pharmacy_feeds.repositories import LoadRepository
from pharmacy_feeds.types import Connection
from tests.constants import HASH_KEY, TODAY
from tests.helpers import read_json, write_feeds

CASES = read_json(Path(__file__).parent / "data" / "issues.json")


def test_every_kind_has_a_case() -> None:
    assert {item["kind"] for case in CASES for item in case["expected"]} == set(IssueKind)


@pytest.mark.parametrize("case", CASES, ids=lambda case: case["name"])
def test_checks(conn: Connection, tmp_path: Path, case: dict[str, Any]) -> None:
    tokens = Tokenizer(KeyedHash(HASH_KEY))
    folder = write_feeds(tmp_path, case["input"])
    load_id = LoadRepository(conn).start()
    Loader(conn, tokens, TODAY).load(folder, load_id)

    apply_checks(conn, load_id)

    found = {
        (issue.kind.value, issue.feed.value, issue.record_token, issue.detail)
        for issue in LoadRepository(conn).find_issues(load_id)
    }
    expected = {
        (
            item["kind"],
            item["feed"],
            _find_token(tokens, item["feed"], item["record"]),
            item["detail"],
        )
        for item in case["expected"]
    }
    assert found == expected


def _find_token(tokens: Tokenizer, feed: str, record: str) -> str:
    """Return the token that stands for a record."""
    if record.startswith("line"):
        return record
    return tokens.patient(record) if feed == FeedName.PATIENTS else tokens.record(feed, record)
