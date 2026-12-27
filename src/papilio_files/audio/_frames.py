from collections.abc import Generator
from pathlib import Path

from av.audio.frame import AudioFrame

from .._internal._media import open_input


def frames(
    source: str | Path, *, start: float = 0, stop: float | None = None
) -> Generator[AudioFrame, None, None]:
    with open_input(source) as src:
        for sample in src.decode(audio=0):
            timestamp = sample.time or 0
            if stop is not None and timestamp >= stop:
                return
            if timestamp >= start:
                yield sample
