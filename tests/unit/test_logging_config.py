"""Tests of logging."""

import json
import logging

from pharmacy_feeds.logging_config import JsonFormatter


def test_format() -> None:
    record = logging.LogRecord("name", logging.INFO, "file", 1, "load=%d", (3,), None)
    record.created = 0

    assert json.loads(JsonFormatter().format(record)) == {
        "at": "1970-01-01T00:00:00+00:00",
        "level": "INFO",
        "logger": "name",
        "message": "load=3",
    }
