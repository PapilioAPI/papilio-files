import csv
from collections.abc import Generator, Iterable
from pathlib import Path

from ..._internal._diagnostics import translate
from ..._internal._paths import output
from ...tools.exceptions import ConversionExc, FilePropertyExc


def dialect(
    source: str | Path, *, encoding: str = "utf-8-sig", size: int = 8192
) -> type[csv.Dialect]:
    if size < 1:
        raise ValueError("Invalid sample limit")
    with (
        translate(ConversionExc, "sniff", OSError, csv.Error, UnicodeError),
        Path(source).open(encoding=encoding, newline="") as file,
    ):
        return csv.Sniffer().sniff(file.read(size))


def rows(
    source: str | Path,
    *,
    encoding: str = "utf-8-sig",
    delimiter: str = ",",
    columns: int | None = None,
) -> Generator[list[str], None, None]:
    with (
        translate(ConversionExc, "csv", OSError, csv.Error, UnicodeError),
        Path(source).open(encoding=encoding, newline="") as file,
    ):
        reader = csv.reader(file, delimiter=delimiter, strict=True)
        for row in reader:
            if columns is not None and len(row) != columns:
                raise FilePropertyExc(f"columns at line {reader.line_num}", len(row), columns)
            yield row


def create(
    target: str | Path,
    data: Iterable[Iterable[object]],
    *,
    encoding: str = "utf-8",
    delimiter: str = ",",
    overwrite: bool = False,
) -> None:
    with (
        translate(ConversionExc, "csv", OSError, csv.Error, UnicodeError),
        output(target, overwrite) as temp,
        temp.open("w", encoding=encoding, newline="") as file,
    ):
        csv.writer(file, delimiter=delimiter).writerows(data)
