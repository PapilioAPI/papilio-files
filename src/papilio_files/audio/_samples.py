from collections.abc import Generator
from pathlib import Path

import av
import numpy as np
from av.error import FFmpegError
from numpy.typing import NDArray

from .._internal._diagnostics import translate
from .._internal._media import open_input
from ..tools.exceptions import ConversionExc


def samples(
    source: str | Path, *, start: float = 0, stop: float | None = None
) -> Generator[tuple[int, NDArray[np.float32]], None, None]:
    """Planar channels, normalized float samples and input sample rate."""
    if start < 0 or (stop is not None and stop <= start):
        raise ValueError("Invalid time range")
    with (
        translate(ConversionExc, "samples", FFmpegError, OSError, ValueError),
        open_input(source) as src,
    ):
        if not src.streams.audio:
            raise ConversionExc(operation="samples")
        track = src.streams.audio[0]
        rate = track.rate
        first = round(start * rate)
        end = round(stop * rate) if stop is not None else None
        offset = 0
        resampler = av.AudioResampler(format="fltp", rate=rate)
        for frame in src.decode(audio=0):
            for part in resampler.resample(frame):
                begin = max(0, first - offset)
                limit = part.samples if end is None else min(part.samples, end - offset)
                if limit > begin:
                    yield rate, np.asarray(part.to_ndarray(), dtype=np.float32)[:, begin:limit]
                offset += part.samples
                if end is not None and offset >= end:
                    return
