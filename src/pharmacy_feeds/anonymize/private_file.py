"""Writing of files that only their owner can read."""

import os
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import TextIO

PRIVATE = 0o600


@contextmanager
def private_file(target: Path) -> Iterator[TextIO]:
    """Open a file that appears only if the block succeeds."""
    temporary = target.with_name(f".{target.name}.tmp")
    try:
        descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, PRIVATE)
        with open(descriptor, "w", newline="") as output:
            yield output
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)
