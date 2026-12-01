"""Tests of KeyedHash."""

import base64
import hashlib
import hmac

import pytest

from pharmacy_feeds.anonymize.keyed_hash import KeyedHash
from tests.constants import HASH_KEY


def digest(message: bytes) -> bytes:
    """Return what the hash should be, worked out separately."""
    return hmac.new(HASH_KEY.encode(), message, hashlib.sha256).digest()


def test_token() -> None:
    expected = base64.b32encode(digest(b"patient:P1")).decode()[:16]

    assert KeyedHash(HASH_KEY).token("patient", "P1", 16) == expected


def test_number() -> None:
    expected = int.from_bytes(digest(b"shift:P1"), "big") % 180

    assert KeyedHash(HASH_KEY).number("shift", "P1", 180) == expected


def test_purpose_and_key_change_the_token() -> None:
    tokens = {
        KeyedHash(HASH_KEY).token("patient", "1", 16),
        KeyedHash(HASH_KEY).token("staff", "1", 16),
        KeyedHash("x" * 32).token("patient", "1", 16),
    }
    assert len(tokens) == 3


def test_short_keys_are_refused() -> None:
    with pytest.raises(ValueError):
        KeyedHash("k" * 31)
