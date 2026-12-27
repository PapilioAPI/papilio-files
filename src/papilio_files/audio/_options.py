from dataclasses import dataclass
from typing import ClassVar, Literal

from av.audio.stream import AudioStream
from av.container import OutputContainer


@dataclass(frozen=True, slots=True, kw_only=True)
class MP3:
    codec: ClassVar[str] = "libmp3lame"
    bitrate: int | None = None
    vbr_quality: int | None = None


@dataclass(frozen=True, slots=True, kw_only=True)
class AAC:
    codec: ClassVar[str] = "aac"
    bitrate: int = 128000


@dataclass(frozen=True, slots=True, kw_only=True)
class Opus:
    codec: ClassVar[str] = "libopus"
    bitrate: int = 128000
    vbr: bool = True


@dataclass(frozen=True, slots=True, kw_only=True)
class FLAC:
    codec: ClassVar[str] = "flac"
    compression_level: int = 5


@dataclass(frozen=True, slots=True, kw_only=True)
class WAV:
    bit_depth: Literal[16, 24, 32] = 16


Options = MP3 | AAC | Opus | FLAC | WAV


def create_track(
    dst: OutputContainer,
    codec: str,
    rate: int,
    layout: str,
    options: Options | None,
    bitrate: int | None = None,
) -> AudioStream:
    params: dict[str, str] = {}
    if options is not None:
        if bitrate is not None:
            raise ValueError("Specify bitrate once")
        if isinstance(options, WAV):
            if codec != "pcm_s16le" or options.bit_depth not in (16, 24, 32):
                raise ValueError("Expected a PCM WAV destination")
            codec = f"pcm_s{options.bit_depth}le"
        else:
            if options.codec != codec:
                raise ValueError("Audio settings do not match the output format")
            if isinstance(options, FLAC):
                if not 0 <= options.compression_level <= 12:
                    raise ValueError("Invalid FLAC compression level")
                params["compression_level"] = str(options.compression_level)
            else:
                bitrate = options.bitrate
                if isinstance(options, Opus):
                    params["vbr"] = "on" if options.vbr else "off"
                if isinstance(options, MP3) and options.vbr_quality is not None:
                    if bitrate is not None or not 0 <= options.vbr_quality <= 9:
                        raise ValueError("Choose MP3 bitrate or VBR quality")
                    params.update(flags="+qscale", global_quality=str(118 * options.vbr_quality))
    stream = dst.add_stream(codec, rate=rate, layout=layout, options=params)
    if not isinstance(stream, AudioStream):
        raise ValueError("Expected audio encoder")
    if bitrate is not None:
        if bitrate <= 0 or codec.startswith("pcm_") or codec == "flac":
            raise ValueError("Unsupported bitrate")
        stream.bit_rate = bitrate
    return stream


def codecs() -> tuple[str, ...]:
    from .._internal._media import encoders

    return encoders("audio")
