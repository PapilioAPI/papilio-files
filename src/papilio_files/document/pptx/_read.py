from collections.abc import Generator
from pathlib import Path
from zipfile import BadZipFile

from ..._internal._diagnostics import translate
from ...tools.exceptions import ConversionExc


def slides(path: str | Path) -> Generator[str, None, None]:
    from pptx import Presentation
    from pptx.exc import PackageNotFoundError
    from pptx.shapes.autoshape import Shape

    with translate(
        ConversionExc, "pptx", OSError, BadZipFile, PackageNotFoundError, KeyError, ValueError
    ):
        deck = Presentation(str(path))
        for slide in deck.slides:
            yield "\n".join(shape.text for shape in slide.shapes if isinstance(shape, Shape))


def notes(path: str | Path) -> Generator[str, None, None]:
    from pptx import Presentation
    from pptx.exc import PackageNotFoundError

    with translate(ConversionExc, "notes", OSError, BadZipFile, PackageNotFoundError, KeyError):
        for slide in Presentation(str(path)).slides:
            frame = slide.notes_slide.notes_text_frame if slide.has_notes_slide else None
            yield frame.text if frame else ""
