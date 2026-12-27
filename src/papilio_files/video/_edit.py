from collections.abc import Callable, Iterable
from fractions import Fraction
from pathlib import Path

import av
from av import VideoFrame
from av.error import FFmpegError

from .._internal._diagnostics import translate
from .._internal._media import open_input
from .._internal._paths import output
from ..audio._options import Options as AudioOptions
from ..audio._track import add_track as audio_track
from ..tools.exceptions import ConversionExc
from ._options import Options
from ._timeline import append
from ._track import add_track as video_track
from ._track import formats


def encode(
    clips: Iterable[tuple[str | Path, float, float | None]],
    target: str | Path,
    overwrite: bool,
    *,
    size: tuple[int, int] | None = None,
    transform: Callable[[VideoFrame], VideoFrame] | None = None,
    options: Options | None = None,
    audio_options: AudioOptions | None = None,
) -> None:
    suffix = Path(target).suffix.lower()
    if suffix not in formats:
        raise ValueError("Unsupported video format")
    with (
        translate(ConversionExc, "video", OSError, FFmpegError, ValueError),
        output(target, overwrite) as temp,
        av.open(str(temp), "w") as dst,
    ):
        video = None
        audio = None
        base = 0.0
        rate = Fraction(30)
        for source, start, stop in clips:
            with open_input(source) as src:
                if video is None:
                    video = video_track(src, dst, suffix, size, None, options=options)
                    audio = audio_track(src, dst, suffix, None, None, None, audio_options)
                    rate = src.streams.video[0].average_rate or rate
                if video is None:
                    raise ConversionExc(operation="video")
                base = append(
                    src,
                    dst,
                    video,
                    audio,
                    start=start,
                    stop=stop,
                    base=base,
                    rate=rate,
                    transform=transform,
                )
        if video is None:
            raise ValueError("Expected video input")
        dst.mux(video.encode())
        if audio is not None:
            dst.mux(audio.encode())


def trim(
    source: str | Path,
    target: str | Path,
    *,
    start: float = 0,
    stop: float | None = None,
    options: Options | None = None,
    audio_options: AudioOptions | None = None,
    overwrite: bool = False,
) -> None:
    if start < 0 or (stop is not None and stop <= start):
        raise ValueError("Invalid trim boundaries")
    encode([(source, start, stop)], target, overwrite, options=options, audio_options=audio_options)


def merge(
    sources: Iterable[str | Path],
    target: str | Path,
    *,
    options: Options | None = None,
    audio_options: AudioOptions | None = None,
    overwrite: bool = False,
) -> None:
    encode(
        ((path, 0, None) for path in sources),
        target,
        overwrite,
        options=options,
        audio_options=audio_options,
    )


def resize(
    source: str | Path,
    target: str | Path,
    size: tuple[int, int],
    *,
    options: Options | None = None,
    audio_options: AudioOptions | None = None,
    overwrite: bool = False,
) -> None:
    encode(
        [(source, 0, None)],
        target,
        overwrite,
        options=options,
        audio_options=audio_options,
        size=size,
    )


def split(
    source: str | Path,
    directory: str | Path,
    cuts: Iterable[float],
    *,
    options: Options | None = None,
    audio_options: AudioOptions | None = None,
    overwrite: bool = False,
) -> list[Path]:
    from .._internal._clips import segments

    results = []
    for path, start, stop in segments(directory, Path(source).suffix, cuts, overwrite):
        if path.resolve() == Path(source).resolve():
            raise ValueError("Segment would replace source")
        trim(
            source,
            path,
            start=start,
            stop=stop,
            options=options,
            audio_options=audio_options,
            overwrite=overwrite,
        )
        results.append(path)
    return results
