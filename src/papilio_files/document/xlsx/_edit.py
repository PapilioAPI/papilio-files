from __future__ import annotations

from collections.abc import Generator
from contextlib import closing, contextmanager
from pathlib import Path
from typing import TYPE_CHECKING
from zipfile import BadZipFile

from ..._internal._diagnostics import translate
from ..._internal._paths import output
from ...tools.exceptions import ConversionExc

if TYPE_CHECKING:
    from openpyxl.workbook.workbook import Workbook as Native


@contextmanager
def edit(
    source: str | Path, target: str | Path, *, overwrite: bool = False
) -> Generator[Native, None, None]:
    """Borrow the native editor. Publish only after a successful context exit."""
    from openpyxl import load_workbook

    with (
        translate(ConversionExc, "edit_xlsx", OSError, BadZipFile),
        output(target, overwrite) as temp,
    ):
        with closing(load_workbook(str(source), keep_links=False)) as document:
            yield document
            document.save(str(temp))
