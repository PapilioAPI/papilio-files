from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING
from zipfile import BadZipFile

from ..._internal._diagnostics import translate
from ..._internal._paths import output
from ...tools.exceptions import ConversionExc

if TYPE_CHECKING:
    from docx.document import Document as Native


@contextmanager
def edit(
    source: str | Path, target: str | Path, *, overwrite: bool = False
) -> Generator[Native, None, None]:
    """Borrow the native editor. Publish only after a successful context exit."""
    from docx import Document

    with (
        translate(ConversionExc, "edit_docx", OSError, BadZipFile),
        output(target, overwrite) as temp,
    ):
        document = Document(str(source))
        yield document
        document.save(str(temp))


def replace(
    source: str | Path, target: str | Path, values: dict[str, str], *, overwrite: bool = False
) -> None:
    """Replace within runs to preserve styling. Placeholders must fit in one run."""
    with edit(source, target, overwrite=overwrite) as doc:
        for paragraph in doc.paragraphs:
            for run in paragraph.runs:
                for key, value in values.items():
                    if key in run.text:
                        run.text = run.text.replace(key, value)
