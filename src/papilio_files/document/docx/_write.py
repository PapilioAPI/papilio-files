from collections.abc import Iterable
from pathlib import Path

from ..._internal._diagnostics import translate
from ..._internal._paths import output
from ...tools.exceptions import ConversionExc


def create(
    target: str | Path, lines: Iterable[str], *, title: str | None = None, overwrite: bool = False
) -> None:
    from docx import Document

    with (
        translate(ConversionExc, "create_docx", OSError, ValueError),
        output(target, overwrite) as temp,
    ):
        document = Document()
        if title:
            document.add_heading(title, level=1)
        for line in lines:
            document.add_paragraph(line)
        document.save(str(temp))
