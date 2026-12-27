from pathlib import Path
from typing import Literal

from av import VideoFrame

from .._internal._media import open_input
from ._edit import encode
from ._options import Options


def dimensions(source: str | Path) -> tuple[int, int]:
    with open_input(source) as src:
        track = src.streams.video[0]
        return track.width, track.height


def crop(
    source: str | Path,
    target: str | Path,
    box: tuple[int, int, int, int],
    *,
    options: Options | None = None,
    overwrite: bool = False,
) -> None:
    size = (box[2] - box[0], box[3] - box[1])
    if min(size) <= 0:
        raise ValueError("Invalid crop")

    def transform(frame: VideoFrame) -> VideoFrame:
        return VideoFrame.from_image(frame.to_image().crop(box))

    encode([(source, 0, None)], target, overwrite, size=size, transform=transform, options=options)


def rotate(
    source: str | Path,
    target: str | Path,
    degrees: Literal[90, 180, 270],
    *,
    options: Options | None = None,
    overwrite: bool = False,
) -> None:
    if degrees not in (90, 180, 270):
        raise ValueError("Invalid angle")
    width, height = dimensions(source)
    size = (width, height) if degrees == 180 else (height, width)

    def transform(frame: VideoFrame) -> VideoFrame:
        return VideoFrame.from_image(frame.to_image().rotate(degrees, expand=True))

    encode([(source, 0, None)], target, overwrite, size=size, transform=transform, options=options)


def watermark(
    source: str | Path,
    target: str | Path,
    stamp: str | Path,
    *,
    position: tuple[int, int] = (0, 0),
    options: Options | None = None,
    overwrite: bool = False,
) -> None:
    from PIL import Image

    with Image.open(stamp) as mark:
        overlay = mark.convert("RGBA")

    def transform(frame: VideoFrame) -> VideoFrame:
        picture = frame.to_image()
        picture.paste(overlay, position, overlay)
        return VideoFrame.from_image(picture)

    encode([(source, 0, None)], target, overwrite, transform=transform, options=options)


def label(
    source: str | Path,
    target: str | Path,
    text: str,
    *,
    font: str | Path,
    size: int,
    position: tuple[int, int] = (0, 0),
    fill: str = "white",
    options: Options | None = None,
    overwrite: bool = False,
) -> None:
    from PIL import ImageDraw, ImageFont

    face = ImageFont.truetype(str(font), size)

    def transform(frame: VideoFrame) -> VideoFrame:
        picture = frame.to_image()
        ImageDraw.Draw(picture).text(position, text, font=face, fill=fill)
        return VideoFrame.from_image(picture)

    encode([(source, 0, None)], target, overwrite, transform=transform, options=options)
