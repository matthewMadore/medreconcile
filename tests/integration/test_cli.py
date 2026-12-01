"""Tests of the commands."""

import sys
from pathlib import Path

import pytest

from pharmacy_feeds import cli
from pharmacy_feeds.feeds import FEEDS
from pharmacy_feeds.types import Connection
from tests.constants import HASH_KEY


@pytest.fixture(autouse=True)
def settings(monkeypatch: pytest.MonkeyPatch, database_url: str) -> None:
    """Set the environment."""
    monkeypatch.setenv("DATABASE_URL", database_url)
    monkeypatch.setenv("ANONYMIZE_KEY", HASH_KEY)


def run(monkeypatch: pytest.MonkeyPatch, *arguments: str) -> int:
    """Run one command and return the exit code."""
    monkeypatch.setattr(sys, "argv", ["pharmacy-feeds", *arguments])
    return cli.main()


def test_every_command(
    conn: Connection,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    feeds, safe = str(tmp_path / "feeds"), tmp_path / "safe"

    assert run(monkeypatch, "sample", "--folder", feeds) == 0
    assert run(monkeypatch, "load", "--folder", feeds) == 0
    assert run(monkeypatch, "report") == 0
    assert run(monkeypatch, "anonymize", "--folder", feeds, "--target", str(safe)) == 0

    assert "DOES NOT ADD UP" in capsys.readouterr().out
    assert {path.name for path in safe.iterdir()} == {feed.file_name for feed in FEEDS}


def test_failures_hide_their_text(
    conn: Connection, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    assert run(monkeypatch, "load", "--folder", "/missing/Ana Brook") == 1
    assert "load failed kind=FileNotFoundError" in caplog.text
    assert "Ana Brook" not in caplog.text
