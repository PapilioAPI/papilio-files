from pathlib import Path
from typing import Literal, NotRequired, TypedDict

from .._internal._diagnostics import translate
from ..tools.exceptions import MetadataExc


class FormatInfo(TypedDict):
    format_name: str
    duration: float | None
    size: int | None
    bit_rate: int | None
    tags: dict[str, str]


class TrackInfo(TypedDict):
    index: int
    codec_type: Literal["video", "audio"]
    codec_name: str
    tags: dict[str, str]
    frames: int | None
    bit_rate: int | None
    fps: NotRequired[float | None]
    width: NotRequired[int]
    height: NotRequired[int]
    sample_rate: NotRequired[int]
    channels: NotRequired[int]


class MediaInfo(TypedDict):
    format: FormatInfo
    streams: list[TrackInfo]


def media(path: str | Path, *, timeout: float | None = None) -> MediaInfo:
    import av
    from av.error import FFmpegError

    from .._internal._media import open_input

    with translate(MetadataExc, "media", FFmpegError, OSError), open_input(path, timeout) as src:
        info: FormatInfo = {
            "format_name": src.format.name,
            "duration": None if src.duration is None else src.duration / av.time_base,
            "size": src.size,
            "bit_rate": src.bit_rate,
            "tags": dict(src.metadata),
        }
        tracks: list[TrackInfo] = []
        for track in (*src.streams.video, *src.streams.audio):
            item: TrackInfo = {
                "index": track.index,
                "frames": track.frames or None,
                "bit_rate": track.codec_context.bit_rate,
                "codec_type": track.type,
                "tags": dict(track.metadata),
                "codec_name": track.codec_context.name,
            }
            if track.type == "video":
                item.update(
                    width=track.width,
                    height=track.height,
                    fps=float(track.average_rate) if track.average_rate else None,
                )
            else:
                item.update(sample_rate=track.rate, channels=track.channels)
            tracks.append(item)
        tracks.sort(key=lambda t: t["index"])
        return {"format": info, "streams": tracks}
