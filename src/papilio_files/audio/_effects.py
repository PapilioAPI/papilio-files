"""Time and gain effects on planar float samples."""

from collections.abc import Generator
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from ..tools.exceptions import ConversionExc
from ._analysis import quiet_ranges
from ._edit import write_blocks
from ._options import Options
from ._samples import samples


def read(source: str | Path) -> tuple[int, NDArray[np.float32]]:
    blocks = []
    rate = 0
    for rate, data in samples(source):
        blocks.append(data)
    if not blocks:
        raise ConversionExc(operation="empty_audio")
    return rate, np.concatenate(blocks, axis=1)


def fade(
    source: str | Path,
    target: str | Path,
    *,
    fade_in: float = 0,
    fade_out: float = 0,
    options: Options | None = None,
    overwrite: bool = False,
) -> None:
    if min(fade_in, fade_out) < 0:
        raise ValueError("Invalid fade duration")
    blocks = faded(source, fade_in, fade_out)
    write_blocks(blocks, target, overwrite, options=options)


def faded(
    source: str | Path, fade_in: float, fade_out: float
) -> Generator[tuple[int, NDArray[np.float32]], None, None]:
    # Header durations can include encoder padding. Count decoded samples for an exact end.
    total = sum(data.shape[1] for _, data in samples(source)) if fade_out else 0
    start = 0
    rate = 0
    for rate, data in samples(source):
        stop = start + data.shape[1]
        first, last = round(rate * fade_in), round(rate * fade_out)
        if start < first or (last and stop > total - last):
            data = data.copy()
            positions = np.arange(start, stop)
            if start < first:
                data *= np.minimum(positions / max(first - 1, 1), 1)
            if last and stop > total - last:
                data *= np.minimum((total - 1 - positions) / max(last - 1, 1), 1)
        yield rate, data
        start = stop
    if start and max(fade_in, fade_out) * rate > start:
        raise ValueError("Invalid fade duration")


def remove_silence(
    source: str | Path,
    target: str | Path,
    *,
    threshold_db: float = -50,
    min_duration: float = 0.25,
    options: Options | None = None,
    overwrite: bool = False,
) -> None:
    intervals = quiet_ranges(source, threshold_db, min_duration)
    write_blocks(audible(source, intervals), target, overwrite, options=options)


def audible(
    source: str | Path, intervals: Generator[tuple[int, int, int], None, None]
) -> Generator[tuple[int, NDArray[np.float32]], None, None]:
    # Advance the silence detector independently so even a long quiet run uses bounded memory.
    interval = next(intervals, None)
    offset = 0
    for rate, data in samples(source):
        end = offset + data.shape[1]
        start = offset
        while interval and interval[1] < end:
            _, before, after = interval
            if before > start:
                yield rate, data[:, start - offset : before - offset]
            start = after
            if after > end:
                break
            interval = next(intervals, None)
        if start < end:
            yield rate, data[:, start - offset :]
        offset = end


def speed(
    source: str | Path,
    target: str | Path,
    factor: float,
    *,
    semitones: float = 0,
    options: Options | None = None,
    overwrite: bool = False,
) -> None:
    from pedalboard import time_stretch

    if factor <= 0:
        raise ValueError("Expected positive speed")
    rate, data = read(source)
    result = time_stretch(data, rate, stretch_factor=factor, pitch_shift_in_semitones=semitones)
    write_blocks([(rate, np.atleast_2d(result))], target, overwrite, options=options)


def pitch(
    source: str | Path,
    target: str | Path,
    semitones: float,
    *,
    options: Options | None = None,
    overwrite: bool = False,
) -> None:
    speed(source, target, 1, semitones=semitones, options=options, overwrite=overwrite)


def measure(rate: int, data: NDArray[np.float32]) -> float:
    from pyloudnorm import Meter

    meter = Meter(rate)
    return float(meter.integrated_loudness(data.T))


def loudness(source: str | Path) -> float:
    rate, data = read(source)
    return measure(rate, data)


def normalize_loudness(
    source: str | Path,
    target: str | Path,
    *,
    lufs: float = -14,
    options: Options | None = None,
    overwrite: bool = False,
) -> None:
    rate, data = read(source)
    measured = measure(rate, data)
    if not np.isfinite(measured):
        raise ConversionExc(operation="loudness")
    gain = 10 ** ((lufs - measured) / 20)
    blocks = ((rate, data[:, i : i + 8192]) for i in range(0, data.shape[1], 8192))
    write_blocks(blocks, target, overwrite, gain=gain, options=options)
