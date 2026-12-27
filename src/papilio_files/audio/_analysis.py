from collections.abc import Generator
from pathlib import Path

import numpy as np

from ._samples import samples


def peak(source: str | Path) -> float:
    maximum = 0.0
    for _, data in samples(source):
        maximum = max(maximum, float(np.abs(data).max()))
    return maximum


def silence(
    source: str | Path, *, threshold_db: float = -50, min_duration: float = 0.25
) -> Generator[tuple[float, float], None, None]:
    """Yield intervals where all channels are below the peak threshold."""
    for rate, start, end in quiet_ranges(source, threshold_db, min_duration):
        yield start / rate, end / rate


def quiet_ranges(
    source: str | Path, threshold_db: float, min_duration: float
) -> Generator[tuple[int, int, int], None, None]:
    if min_duration < 0 or threshold_db > 0:
        raise ValueError("Invalid silence thresholds")
    limit = 10 ** (threshold_db / 20)
    offset = 0
    start = None
    rate = 1
    for rate, data in samples(source):
        quiet = np.max(np.abs(data), axis=0) <= limit
        changes = np.flatnonzero(np.diff(quiet, prepend=start is not None))
        for index in changes:
            moment = offset + int(index)
            if start is None:
                start = moment
            else:
                if moment - start >= min_duration * rate:
                    yield rate, start, moment
                start = None
        offset += data.shape[1]
    if start is not None and offset - start >= min_duration * rate:
        yield rate, start, offset


def waveform(source: str | Path, *, window: int = 1024) -> Generator[float, None, None]:
    """One absolute peak per window of samples across channels."""
    if window < 1:
        raise ValueError("Invalid sample window")
    tail = np.empty(0, dtype=np.float32)
    for _, data in samples(source):
        peaks = np.concatenate((tail, np.max(np.abs(data), axis=0)))
        end = peaks.size // window * window
        yield from map(float, peaks[:end].reshape(-1, window).max(axis=1))
        tail = peaks[end:]
    if tail.size:
        yield float(tail.max())
