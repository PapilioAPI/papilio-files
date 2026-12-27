from collections.abc import Iterable
from pathlib import Path

from ..._internal._diagnostics import translate
from ..._internal._paths import output
from ...tools.exceptions import ConversionExc


def create(
    target: str | Path, content: Iterable[tuple[str, str]], *, overwrite: bool = False
) -> None:
    from pptx import Presentation
    from pptx.shapes.autoshape import Shape

    with (
        translate(ConversionExc, "create_pptx", OSError, ValueError),
        output(target, overwrite) as temp,
    ):
        deck = Presentation()
        for title, body in content:
            slide = deck.slides.add_slide(deck.slide_layouts[1])
            heading = slide.shapes.title
            if heading is not None:
                heading.text = title
            placeholder = slide.placeholders[1]
            if isinstance(placeholder, Shape):
                placeholder.text = body
        deck.save(str(temp))
