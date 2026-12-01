"""Walking of nested JSON by path."""

import json
from collections.abc import Callable
from typing import Any

type Json = Any
DISCRIMINATOR = "system"


def flatten(value: Json, path: str = "") -> dict[str, str]:
    """Return every leaf by its exact position, as text."""
    found: dict[str, str] = {}

    def keep(position: str, _: str, leaf: str) -> str:
        """Record one leaf."""
        found[position] = leaf
        return leaf

    transform(value, keep, path, path)
    return found


def transform(
    value: Json, change: Callable[[str, str, str], str], position: str = "", path: str = ""
) -> Json:
    """Return a copy with every text leaf changed.

    Numbers and booleans are offered as text but must be kept.

    The change receives the leaf's exact position, its general path and
    its value. List items with a system are named after it.
    """
    if isinstance(value, dict):
        return {
            key: transform(item, change, _join(position, key), _join(path, key))
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [
            transform(item, change, f"{position}[{index}]", f"{path}[{_label(item)}]")
            for index, item in enumerate(value)
        ]
    if isinstance(value, str):
        return change(position, path, value)
    if value is None:
        return None
    text = json.dumps(value)
    if change(position, path, text) != text:
        raise ValueError(f"only text can be replaced at {path}")
    return value


def _join(path: str, key: str) -> str:
    """Add a key to a path."""
    return f"{path}.{key}" if path else key


def _label(item: Json) -> str:
    """Return the system of a list item, if it has one."""
    return str(item.get(DISCRIMINATOR, "")) if isinstance(item, dict) else ""
