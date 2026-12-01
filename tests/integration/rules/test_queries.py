"""Tests of the rules, with the full feeds and the flags expected."""

from pathlib import Path
from typing import Any

import pytest

from pharmacy_feeds.anonymize.keyed_hash import KeyedHash
from pharmacy_feeds.enums import Rule
from pharmacy_feeds.pipeline.loader import Loader
from pharmacy_feeds.pipeline.tokenizer import Tokenizer
from pharmacy_feeds.repositories import LoadRepository
from pharmacy_feeds.rules.apply_rules import apply_rules
from pharmacy_feeds.types import Connection
from tests.constants import HASH_KEY, TODAY
from tests.helpers import read_json, write_feeds

DATA = Path(__file__).parent / "data"
CASES = [
    pytest.param(case, id=f"{path.stem}: {case['name']}")
    for path in sorted(DATA.glob("*.json"))
    for case in read_json(path)
]


def test_every_rule_has_cases() -> None:
    assert {path.stem for path in DATA.glob("*.json")} == {*Rule, "normal"}


@pytest.mark.parametrize("case", CASES)
def test_rules(conn: Connection, tmp_path: Path, case: dict[str, Any]) -> None:
    tokens = Tokenizer(KeyedHash(HASH_KEY))
    folder = write_feeds(tmp_path, case["input"])
    load_id = LoadRepository(conn).start()
    Loader(conn, tokens, TODAY).load(folder, load_id)

    count = apply_rules(conn, load_id)

    found = [
        {
            "rule": flag.rule,
            "staff": flag.staff_token,
            "patient": flag.patient_token,
            "unit": flag.unit,
            "ndc": flag.ndc,
            "at": flag.at.isoformat() if flag.at else None,
            "detail": flag.detail,
        }
        for flag in LoadRepository(conn).find_flags(load_id)
    ]
    expected = [
        {
            "rule": flag["rule"],
            "staff": tokens.staff(flag["staff_id"]),
            "patient": tokens.patient(flag["patient_id"]) if flag["patient_id"] else None,
            "unit": flag["unit"],
            "ndc": flag["ndc"],
            "at": flag["at"],
            "detail": flag["detail"],
        }
        for flag in case["expected"]
    ]
    assert found == expected
    assert count == len(expected)
