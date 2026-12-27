"""Frame-wise transcoding through PyAV, entirely in the calling process."""

from pathlib import Path
from time import monotonic

import av
from av.error import FFmpegError

from .._internal._diagnostics import translate
from .._internal._media import open_input
from .._internal._paths import output
from ..audio import _track as audio
from ..tools.exceptions import ConversionExc
from ..video import _track as video


def convert(
    source: str | Path,
    target: str | Path,
    *,
    overwrite: bool = False,
    timeout: float | None = None,
    size: tuple[int, int] | None = None,
    sample_rate: int | None = None,
    layout: str | None = None,
    audio_bitrate: int | None = None,
    video_bitrate: int | None = None,
    fps: int | None = None,
    video_options: video.Options | None = None,
    audio_options: audio.Options | None = None,
    video_index: int = 0,
    audio_index: int = 0,
) -> None:
    if fps is not None and fps <= 0:
        raise ValueError("Invalid frame rate")
    suffix = Path(target).suffix.lower()
    if suffix not in audio.formats and suffix not in video.formats:
        raise ValueError("Unsupported destination format")
    deadline = None if timeout is None else monotonic() + timeout
    with (
        output(target, overwrite) as temp,
        translate(ConversionExc, "media", FFmpegError, OSError, ValueError),
    ):
        with open_input(source, timeout) as src, av.open(str(temp), mode="w") as dst:
            picture = video.add_track(
                src, dst, suffix, size, video_bitrate, fps, video_options, video_index
            )
            graph = video.rate_filter(src, fps, video_index) if fps and picture else None
            sound = audio.add_track(
                src, dst, suffix, sample_rate, layout, audio_bitrate, audio_options, audio_index
            )
            for packet in src.demux(
                video=video_index if picture else (), audio=audio_index if sound else ()
            ):
                if deadline is not None and monotonic() >= deadline:
                    raise TimeoutError
                if packet.stream.type == "video" and picture is not None:
                    for frame in src.streams.video[video_index].decode(packet):
                        if graph is None:
                            dst.mux(picture.encode(frame))
                        else:
                            for image in video.filter_frames(graph, frame):
                                dst.mux(picture.encode(image))
                elif packet.stream.type == "audio" and sound is not None:
                    for sample in src.streams.audio[audio_index].decode(packet):
                        dst.mux(sound.encode(sample))
            if picture is not None:
                if graph is not None:
                    for final in video.filter_frames(graph, None):
                        dst.mux(picture.encode(final))
                dst.mux(picture.encode())
            if sound is not None:
                dst.mux(sound.encode())


def formats() -> tuple[str, ...]:
    """Destination suffixes with both muxer and encoder available in this build."""
    from ..audio import formats as audio_formats
    from ..video import formats as video_formats

    return tuple(sorted(audio_formats() + video_formats()))
