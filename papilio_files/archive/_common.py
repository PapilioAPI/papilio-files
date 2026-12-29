from collections.abc import Generator, Iterable
from pathlib import Path
from typing import IO

from ..tools.exceptions import FileTooLargeExc


def sources(paths: Iterable[str | Path]) -> Generator[Path, None, None]:
    seen: set[str] = set()
    for path in paths:
        file = Path(path)
        if file.name in seen or not file.is_file():
            raise ValueError("Expected regular files with distinct names")
        seen.add(file.name)
        yield file


def unpack(source: IO[bytes], path: Path, limit: int) -> None:
    if limit < 0:
        raise ValueError("Expected a non-negative limit")
    # Read one byte past the budget to distinguish EOF from a larger member.
    remaining = limit + 1
    with path.open("wb") as target:
        while remaining:
            size = min(262144, remaining)
            part = source.read(size)
            if not part:
                return
            remaining -= len(part)
            if remaining <= 0:
                raise FileTooLargeExc(limit)
            target.write(part)
