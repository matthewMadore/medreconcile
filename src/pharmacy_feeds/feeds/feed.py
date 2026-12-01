"""What every feed provides."""

from abc import ABC, abstractmethod
from collections.abc import Iterator
from pathlib import Path
from typing import Any

from pharmacy_feeds.enums import FeedName
from pharmacy_feeds.models import Reject


class Feed[Record](ABC):
    """Reads one file into records, setting bad rows aside."""

    name: FeedName
    file_name: str

    @abstractmethod
    def read_rows(self, path: Path) -> Iterator[tuple[int, Any]]:
        """Return each row with its line number."""

    @abstractmethod
    def parse(self, row: Any) -> Record:
        """Return a row as a record, or raise."""

    def read(self, folder: Path) -> Iterator[Record | Reject]:
        """Return every record, and a reject for each bad row.

        The reject says what kind of problem it was. It never holds the
        row, which may be personal.
        """
        for line, row in self.read_rows(folder / self.file_name):
            try:
                yield self.parse(row)
            except (
                ArithmeticError,
                AttributeError,
                KeyError,
                IndexError,
                TypeError,
                ValueError,
            ) as error:
                yield Reject(self.name, line, type(error).__name__)
