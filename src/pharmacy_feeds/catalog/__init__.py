"""What each field of each feed reveals."""

from pharmacy_feeds.catalog.catalogs import CATALOGS
from pharmacy_feeds.catalog.classify import classify
from pharmacy_feeds.catalog.unclassified_field_error import UnclassifiedFieldError

__all__ = [
    "CATALOGS",
    "UnclassifiedFieldError",
    "classify",
]
