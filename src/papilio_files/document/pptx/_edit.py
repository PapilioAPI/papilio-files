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
    from pptx.presentation import Presentation as Native


@contextmanager
def edit(
    source: str | Path, target: str | Path, *, overwrite: bool = False
) -> Generator[Native, None, None]:
    """Borrow the native editor. Publish only after a successful context exit."""
    from pptx import Presentation

    with (
        translate(ConversionExc, "edit_pptx", OSError, BadZipFile),
        output(target, overwrite) as temp,
    ):
        document = Presentation(str(source))
        yield document
        document.save(str(temp))


def replace(
    source: str | Path, target: str | Path, values: dict[str, str], *, overwrite: bool = False
) -> None:
    from pptx.shapes.autoshape import Shape

    with edit(source, target, overwrite=overwrite) as deck:
        for slide in deck.slides:
            for shape in slide.shapes:
                if isinstance(shape, Shape) and shape.has_text_frame:
                    for paragraph in shape.text_frame.paragraphs:
                        for run in paragraph.runs:
                            for key, value in values.items():
                                if key in run.text:
                                    run.text = run.text.replace(key, value)
