"""Tests of the meanings."""

from pharmacy_feeds.enums import Rule
from pharmacy_feeds.rules.meanings import MEANINGS


def test_every_rule_has_a_meaning() -> None:
    assert set(MEANINGS) == set(Rule)
