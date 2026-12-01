"""Tests of private_file."""

import stat
from pathlib import Path

import pytest

from pharmacy_feeds.anonymize.private_file import private_file


def test_only_the_owner_can_read(tmp_path: Path) -> None:
    target = tmp_path / "safe.csv"
    with private_file(target) as output:
        output.write("safe")

    assert target.read_text() == "safe"
    assert stat.S_IMODE(target.stat().st_mode) == 0o600


def test_nothing_is_left_after_a_failure(tmp_path: Path) -> None:
    with pytest.raises(RuntimeError), private_file(tmp_path / "safe.csv") as output:
        output.write("half")
        raise RuntimeError

    assert list(tmp_path.iterdir()) == []
