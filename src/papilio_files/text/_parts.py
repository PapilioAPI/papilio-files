from collections.abc import Iterable
from itertools import islice
from pathlib import Path

from .._internal._diagnostics import translate
from .._internal._paths import output
from ..tools.exceptions import ConversionExc
from ._lines import lines


def merge(
    sources: Iterable[str | Path],
    target: str | Path,
    *,
    encoding: str = "utf-8",
    separator: str = "",
    overwrite: bool = False,
) -> None:
    with (
        translate(ConversionExc, "merge", OSError, UnicodeError),
        output(target, overwrite) as temp,
        temp.open("w", encoding=encoding, newline="") as dest,
    ):
        for index, path in enumerate(sources):
            if index:
                dest.write(separator)
            dest.writelines(lines(path, encoding=encoding))


def split(
    source: str | Path,
    directory: str | Path,
    *,
    every: int,
    encoding: str = "utf-8",
    overwrite: bool = False,
) -> list[Path]:
    if every < 1:
        raise ValueError("Expected positive line count")
    stream = lines(source, encoding=encoding)
    paths = []
    for number, first in enumerate(stream, 1):
        path = Path(directory) / f"{Path(source).stem}.{number}.txt"
        with (
            translate(ConversionExc, "split", OSError, UnicodeError),
            output(path, overwrite) as temp,
            temp.open("w", encoding=encoding, newline="") as dest,
        ):
            dest.write(first)
            dest.writelines(islice(stream, every - 1))
        paths.append(path)
    return paths
