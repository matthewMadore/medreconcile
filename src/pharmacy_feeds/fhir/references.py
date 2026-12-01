"""Reading of FHIR references, such as Patient/123."""

from typing import Any

HISTORY = "/_history/"


def split_reference(value: str) -> tuple[str, str]:
    """Return the type and the ID, leaving out address and version.

    The type is empty if the reference does not say it.
    """
    address = value.strip().partition(HISTORY)[0]
    start, _, identifier = address.rpartition("/")
    return start.rpartition("/")[2], identifier


def read_reference(reference: Any, expected: str) -> str:
    """Return the ID, or raise if it is not of the type expected."""
    kind, identifier = split_reference(reference["reference"])
    if kind != expected or not identifier:
        raise ValueError("the reference is to something else")
    return identifier
