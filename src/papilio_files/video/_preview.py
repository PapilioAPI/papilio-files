from collections.abc import Iterable
from pathlib import Path

from .._internal._paths import output
from ._frames import frames


def storyboard(
    source: str | Path,
    target: str | Path,
    times: Iterable[float],
    *,
    columns: int = 4,
    cell: tuple[int, int] = (240, 135),
    overwrite: bool = False,
) -> None:
    from PIL import Image, ImageOps

    points = list(times)
    if not points or points[0] < 0 or points != sorted(points) or columns < 1 or min(cell) < 1:
        raise ValueError("Expected ordered times and positive grid dimensions")
    w, h = cell
    canvas = Image.new("RGB", (columns * w, ((len(points) + columns - 1) // columns) * h))
    index = 0
    for frame in frames(source):
        while index < len(points) and (frame.time or 0) >= points[index]:
            canvas.paste(
                ImageOps.pad(frame.to_image(), cell), (index % columns * w, index // columns * h)
            )
            index += 1
        if index == len(points):
            break
    if index != len(points):
        raise ValueError("Time outside video")
    with output(target, overwrite) as temp:
        canvas.save(temp)


def animation(
    source: str | Path,
    target: str | Path,
    *,
    stop: float,
    start: float = 0,
    fps: int = 10,
    fit: tuple[int, int] | None = None,
    loop: int = 0,
    overwrite: bool = False,
) -> None:
    if Path(target).suffix.lower() not in {".gif", ".webp"} or not 1 <= fps <= 100 or stop <= start:
        raise ValueError("Expected GIF or WebP, valid time range and fps")
    images = []
    for frame in frames(source, start=start, stop=stop):
        if (frame.time or 0) < start + len(images) / fps:
            continue
        picture = frame.to_image()
        if fit:
            picture.thumbnail(fit)
        images.append(picture)
    if not images:
        raise ValueError("Empty preview")
    with output(target, overwrite) as temp:
        images[0].save(
            temp, save_all=True, append_images=images[1:], duration=round(1000 / fps), loop=loop
        )
