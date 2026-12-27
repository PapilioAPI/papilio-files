from collections.abc import Iterable
from contextlib import closing
from pathlib import Path

from ..._internal._diagnostics import translate
from ..._internal._paths import output
from ...tools.exceptions import ConversionExc
from ._read import rows


def create(
    target: str | Path,
    data: Iterable[Iterable[object]],
    *,
    sheet: str = "Sheet",
    overwrite: bool = False,
) -> None:
    from openpyxl import Workbook

    with (
        translate(ConversionExc, "create_xlsx", OSError, ValueError),
        output(target, overwrite) as temp,
        closing(Workbook(write_only=True)) as book,
    ):
        page = book.create_sheet(sheet)
        for row in data:
            page.append(row if isinstance(row, (list, tuple, range)) else tuple(row))
        book.save(temp)


def to_csv(
    source: str | Path,
    target: str | Path,
    *,
    sheet: str | None = None,
    delimiter: str = ",",
    encoding: str = "utf-8",
    overwrite: bool = False,
) -> None:
    import csv

    with (
        translate(ConversionExc, "csv", OSError, csv.Error),
        output(target, overwrite) as temp,
        temp.open("w", encoding=encoding, newline="") as file,
    ):
        csv.writer(file, delimiter=delimiter).writerows(rows(source, sheet=sheet))
