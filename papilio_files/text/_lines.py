from collections.abc import Generator
from pathlib import Path

from ..diagnostics import translate
from ..paths import output
from ..tools.exceptions import ConversionExc


def lines(
    path: str | Path, *, encoding: str = "utf-8", start: int = 1, stop: int | None = None
) -> Generator[str, None, None]:
    """One-based inclusive line range, preserving original line endings."""
    from itertools import islice

    if start < 1 or (stop is not None and stop < start):
        raise ValueError("Invalid line range")
    with (
        translate(ConversionExc, "lines", OSError, UnicodeError, LookupError),
        Path(path).open(encoding=encoding, newline="") as src,
    ):
        yield from islice(src, start - 1, stop)


def search(
    source: str | Path, needle: str, *, encoding: str = "utf-8", ignore_case: bool = False
) -> Generator[tuple[int, str], None, None]:
    match = needle.casefold() if ignore_case else needle
    stream = lines(source, encoding=encoding)
    for index, line in enumerate(stream, 1):
        if match in (line.casefold() if ignore_case else line):
            yield index, line


def replace(
    source: str | Path,
    target: str | Path,
    old: str,
    new: str,
    *,
    encoding: str = "utf-8",
    overwrite: bool = False,
) -> int:
    if not old:
        raise ValueError("Empty search string")
    count = 0
    with (
        translate(ConversionExc, "replace", OSError, UnicodeError),
        output(target, overwrite) as temp,
        temp.open("w", encoding=encoding, newline="") as dest,
    ):
        for line in lines(source, encoding=encoding):
            count += line.count(old)
            changed = line.replace(old, new)
            dest.write(changed)
    return count
