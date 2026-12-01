"""Checking of what a FHIR resource is."""

from typing import Any


def require_type(resource: Any, expected: str) -> None:
    """Raise if this is another kind of resource."""
    if resource["resourceType"] != expected:
        raise ValueError("another kind of resource")
