"""Tests of Tokenizer."""

import re
from dataclasses import replace

from pharmacy_feeds.anonymize.keyed_hash import KeyedHash
from pharmacy_feeds.pipeline.tokenizer import Tokenizer
from tests.constants import HASH_KEY
from tests.patients import ANA, copy_ana

TOKENS = Tokenizer(KeyedHash(HASH_KEY))


def test_patient_staff_and_record() -> None:
    tokens = [TOKENS.patient("1"), TOKENS.staff("1"), TOKENS.record("orders", "1")]

    assert [token[0] for token in tokens] == ["P", "S", "R"]
    assert all(re.fullmatch("[PSR][A-Z2-7]{16}", token) for token in tokens)
    assert len({token[1:] for token in tokens}) == 3
    assert TOKENS.record("orders", "1") != TOKENS.record("encounters", "1")


def test_ssn_ignores_how_it_is_written() -> None:
    assert TOKENS.ssn("123-45-6789") == TOKENS.ssn("123456789")
    assert TOKENS.ssn("123-45-6789") != TOKENS.ssn("123-45-6780")


def test_person_ignores_capitals() -> None:
    assert TOKENS.person(ANA) == TOKENS.person(copy_ana(first_name="ANA"))
    assert TOKENS.person(ANA) != TOKENS.person(copy_ana(last_name="Brooke"))


def test_person_keeps_the_parts_apart() -> None:
    joined = replace(ANA, first_name="AnaB", last_name="rook")

    assert TOKENS.person(ANA) != TOKENS.person(joined)


def test_swapped_person() -> None:
    swapped = copy_ana(first_name="Brook", last_name="Ana")

    assert TOKENS.swapped_person(ANA) == TOKENS.person(swapped)
