"""Writing of the sample feeds."""

from datetime import UTC, datetime
from pathlib import Path

from pharmacy_feeds.sample.hospital import Hospital
from pharmacy_feeds.sample.story import plant_problems

START = datetime(2026, 11, 28, 7, tzinfo=UTC)


def write_sample(folder: Path) -> None:
    """Write one day, with problems planted in it."""
    hospital = Hospital(START)
    hospital.run_routine()
    plant_problems(hospital)
    hospital.close_day()
    hospital.write(folder)
