from collections.abc import Generator
from contextlib import closing
from pathlib import Path
from zipfile import BadZipFile

from ..._internal._diagnostics import translate
from ...tools.exceptions import ConversionExc


def rows(
    path: str | Path, *, sheet: str | None = None, data_only: bool = True
) -> Generator[tuple[object, ...], None, None]:
    from openpyxl import load_workbook
    from openpyxl.utils.exceptions import InvalidFileException

    with (
        translate(
            ConversionExc, "xlsx", OSError, BadZipFile, InvalidFileException, KeyError, ValueError
        ),
        closing(load_workbook(path, read_only=True, data_only=data_only, keep_links=False)) as book,
    ):
        selected = book[sheet] if sheet else book.worksheets[0]
        for row in selected.iter_rows(values_only=True):
            yield tuple(row)


def sheets(path: str | Path) -> list[str]:
    from openpyxl import load_workbook
    from openpyxl.utils.exceptions import InvalidFileException

    with (
        translate(ConversionExc, "sheets", OSError, BadZipFile, InvalidFileException, KeyError),
        closing(load_workbook(path, read_only=True, keep_links=False)) as book,
    ):
        return book.sheetnames
