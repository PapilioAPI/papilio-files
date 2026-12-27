from collections.abc import Generator, Iterable
from fractions import Fraction
from pathlib import Path

import av
import numpy as np
from av.error import FFmpegError
from numpy.typing import NDArray

from .._internal._diagnostics import translate
from .._internal._paths import output
from ..tools.exceptions import ConversionExc
from ._analysis import peak
from ._options import Options, create_track
from ._samples import samples
from ._track import formats


def encode(
    clips: Iterable[tuple[str | Path, float, float | None]],
    target: str | Path,
    overwrite: bool,
    *,
    gain: float = 1,
    options: Options | None = None,
) -> None:
    write_blocks(clip_blocks(clips), target, overwrite, gain=gain, options=options)


def clip_blocks(
    clips: Iterable[tuple[str | Path, float, float | None]],
) -> Generator[tuple[int, NDArray[np.float32]], None, None]:
    for path, start, stop in clips:
        found = False
        for block in samples(path, start=start, stop=stop):
            found = True
            yield block
        if not found:
            raise ConversionExc(operation="empty_clip")


def write_blocks(
    blocks: Iterable[tuple[int, NDArray[np.float32]]],
    target: str | Path,
    overwrite: bool,
    *,
    gain: float = 1,
    options: Options | None = None,
) -> None:
    codec = formats.get(Path(target).suffix.lower())
    if codec is None:
        raise ValueError("Unsupported audio format")
    with (
        translate(ConversionExc, "audio", FFmpegError, OSError, ValueError),
        output(target, overwrite) as temp,
        av.open(str(temp), "w") as dst,
    ):
        stream = None
        input_rate = 0
        offset = 0
        for rate, data in blocks:
            channels = data.shape[0]
            if channels not in (1, 2):
                raise ValueError("Expected mono or stereo audio")
            layout = "mono" if channels == 1 else "stereo"
            if stream is None:
                stream = create_track(
                    dst, codec, 48000 if codec == "libopus" else rate, layout, options
                )
                input_rate = rate
            elif rate != input_rate or stream.layout.name != layout:
                raise ValueError("Mismatched audio formats")
            values = np.clip(data if gain == 1 else data * gain, -1, 1, order="C")
            frame = av.AudioFrame.from_ndarray(values, format="fltp", layout=layout)
            frame.sample_rate = rate
            frame.time_base = Fraction(1, rate)
            frame.pts = offset
            dst.mux(stream.encode(frame))
            offset += frame.samples
        if stream is None:
            raise ValueError("No audio")
        dst.mux(stream.encode())


def trim(
    source: str | Path,
    target: str | Path,
    *,
    start: float = 0,
    stop: float | None = None,
    options: Options | None = None,
    overwrite: bool = False,
) -> None:
    encode([(source, start, stop)], target, overwrite, options=options)


def merge(
    sources: Iterable[str | Path],
    target: str | Path,
    *,
    options: Options | None = None,
    overwrite: bool = False,
) -> None:
    encode(((path, 0, None) for path in sources), target, overwrite, options=options)


def volume(
    source: str | Path,
    target: str | Path,
    db: float,
    *,
    options: Options | None = None,
    overwrite: bool = False,
) -> None:
    encode([(source, 0, None)], target, overwrite, options=options, gain=10 ** (db / 20))


def normalize(
    source: str | Path,
    target: str | Path,
    *,
    peak_db: float = -1,
    options: Options | None = None,
    overwrite: bool = False,
) -> None:
    if peak_db > 0:
        raise ValueError("Expected a non-positive peak")
    maximum = peak(source)
    gain = 10 ** (peak_db / 20) / maximum if maximum else 1
    encode([(source, 0, None)], target, overwrite, options=options, gain=gain)


def split(
    source: str | Path,
    directory: str | Path,
    cuts: Iterable[float],
    *,
    options: Options | None = None,
    overwrite: bool = False,
) -> list[Path]:
    from .._internal._clips import segments

    results = []
    for path, start, stop in segments(directory, Path(source).suffix, cuts, overwrite):
        if path.resolve() == Path(source).resolve():
            raise ValueError("Segment would replace source")
        trim(source, path, start=start, stop=stop, options=options, overwrite=overwrite)
        results.append(path)
    return results
