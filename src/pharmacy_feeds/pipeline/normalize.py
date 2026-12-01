"""Removal of differences that mean nothing."""

import re
import unicodedata
from functools import lru_cache

CACHED = 100_000


@lru_cache(CACHED)
def normalize_text(value: str) -> str:
    """Return lowercase letters and digits without accents."""
    plain = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]", "", plain.lower())


def normalize_digits(value: str) -> str:
    """Return only the digits."""
    return re.sub(r"\D", "", value)
