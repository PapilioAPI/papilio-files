from collections.abc import Generator
from pathlib import Path
from zipfile import BadZipFile

from ..._internal._diagnostics import translate
from ...tools.exceptions import ConversionExc


def paragraphs(path: str | Path) -> Generator[str, None, None]:
    from docx import Document
    from docx.opc.exceptions import PackageNotFoundError

    with translate(
        ConversionExc, "docx", OSError, BadZipFile, PackageNotFoundError, KeyError, ValueError
    ):
        document = Document(str(path))
        for paragraph in document.paragraphs:
            yield paragraph.text


def tables(path: str | Path) -> Generator[list[list[str]], None, None]:
    from docx import Document
    from docx.opc.exceptions import PackageNotFoundError

    with translate(ConversionExc, "tables", OSError, BadZipFile, PackageNotFoundError, KeyError):
        for table in Document(str(path)).tables:
            yield [[cell.text for cell in row.cells] for row in table.rows]


def headings(path: str | Path) -> Generator[tuple[str, str], None, None]:
    from docx import Document
    from docx.opc.exceptions import PackageNotFoundError

    with translate(ConversionExc, "headings", OSError, BadZipFile, PackageNotFoundError, KeyError):
        for para in Document(str(path)).paragraphs:
            if para.style and para.style.name and para.style.name.startswith("Heading"):
                yield para.style.name, para.text
