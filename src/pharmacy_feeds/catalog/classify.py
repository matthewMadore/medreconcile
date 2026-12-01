"""Lookup of what each field reveals."""

from collections.abc import Iterable

from pharmacy_feeds.catalog.unclassified_field_error import UnclassifiedFieldError
from pharmacy_feeds.enums import PiiKind


def classify(names: Iterable[str], catalog: dict[str, PiiKind]) -> dict[str, PiiKind]:
    """Return the kind of every field, or raise if one is missing."""
    kinds = {name: catalog.get(name) for name in names}
    missing = sorted(name for name, kind in kinds.items() if kind is None)
    if missing:
        raise UnclassifiedFieldError(f"no classification for: {', '.join(missing)}")
    return {name: kind for name, kind in kinds.items() if kind is not None}
