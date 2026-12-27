from functools import cache
from typing import Literal

from av.audio.stream import AudioStream
from av.container import InputContainer, OutputContainer

from .._internal._media import available
from ..tools.exceptions import ConversionExc
from ._options import Options, create_track

AudioCodec = Literal["libmp3lame", "pcm_s16le", "flac", "libopus", "aac"]
formats: dict[str, AudioCodec] = {
    ".mp3": "libmp3lame",
    ".wav": "pcm_s16le",
    ".flac": "flac",
    ".ogg": "libopus",
    ".opus": "libopus",
    ".aac": "aac",
    ".m4a": "aac",
}


def add_track(
    src: InputContainer,
    dst: OutputContainer,
    suffix: str,
    rate: int | None,
    layout: str | None,
    bitrate: int | None,
    options: Options | None = None,
    index: int = 0,
) -> AudioStream | None:
    if not src.streams.audio:
        if suffix in formats:
            raise ConversionExc(operation="audio")
        return None
    track = src.streams.audio[index]
    codec = formats.get(suffix, "libopus" if suffix == ".webm" else "aac")
    frequency = rate or (48000 if codec == "libopus" else track.rate)
    channels = layout or {1: "mono", 2: "stereo"}.get(track.channels, track.layout.name)
    return create_track(dst, codec, frequency, channels, options, bitrate)


@cache
def supported_formats() -> tuple[str, ...]:
    return available(formats)
