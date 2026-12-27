from collections.abc import Generator
from pathlib import Path

from av.video.frame import VideoFrame

from .._internal._media import open_input
from .._internal._paths import output


def frames(
    source: str | Path, *, start: float = 0, stop: float | None = None, every: int = 1
) -> Generator[VideoFrame, None, None]:
    if start < 0 or every < 1:
        raise ValueError("Invalid frame selection")
    with open_input(source) as src:
        for index, frame in enumerate(src.decode(video=0)):
            timestamp = frame.time or 0
            if stop is not None and timestamp >= stop:
                return
            if timestamp >= start and index % every == 0:
                yield frame


def thumbnail(
    source: str | Path,
    target: str | Path,
    *,
    at: float = 0,
    fit: tuple[int, int] | None = None,
    overwrite: bool = False,
) -> None:
    from contextlib import closing

    with closing(frames(source, start=at)) as pictures:
        frame = next(pictures, None)
        if frame is None:
            raise ValueError("No matching frame")
        picture = frame.to_image()
    if fit:
        picture.thumbnail(fit)
    with output(target, overwrite) as temp:
        picture.save(temp)
