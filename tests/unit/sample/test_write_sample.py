"""Tests of write_sample."""

from pathlib import Path

from pharmacy_feeds.sample.write_sample import write_sample


def read(folder: Path) -> dict[str, str]:
    """Return every file."""
    return {path.name: path.read_text() for path in folder.iterdir()}


def test_the_sample_is_repeatable(tmp_path: Path) -> None:
    write_sample(tmp_path / "a")
    write_sample(tmp_path / "b")

    assert read(tmp_path / "a") == read(tmp_path / "b")
