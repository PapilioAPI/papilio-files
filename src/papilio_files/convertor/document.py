from pathlib import Path

from .._internal._diagnostics import translate
from .._internal._paths import output
from ..document import docx, pptx, xlsx
from ..tools.exceptions import ConversionExc

__all__ = ["text"]


def text(source: str | Path, target: str | Path, *, overwrite: bool = False) -> None:
    suffix = Path(source).suffix.lower()
    if suffix == ".xlsx":
        xlsx.to_csv(source, target, delimiter="\t", overwrite=overwrite)
        return
    if suffix == ".pdf":
        from ..document.pdf import text as extract
    else:
        extract = {".pptx": pptx.slides, ".docx": docx.paragraphs}.get(suffix)
    if extract is None:
        raise ValueError("Unsupported document format")
    with (
        translate(ConversionExc, "text", OSError),
        output(target, overwrite) as temp,
        temp.open("w", encoding="utf-8") as file,
    ):
        for line in extract(source):
            file.write(line + "\n")
