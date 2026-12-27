from collections.abc import Mapping
from functools import cache
from pathlib import Path

import av
from av.container import InputContainer
from av.error import FFmpegError
from av.format import ContainerFormat


def open_input(path: str | Path, timeout: float | None = None) -> InputContainer:
    options = {
        "protocol_whitelist": "file",
        "format_whitelist": (
            "mov,matroska,webm,wav,flac,ogg,mp3,aac,avi,mpeg,mpegts,flv,aiff,srt,webvtt,ass"
        ),
    }
    return av.open(str(Path(path).absolute()), mode="r", options=options, timeout=timeout)


@cache
def encoders(kind: str) -> tuple[str, ...]:
    result = []
    for name in sorted(av.codecs_available):
        try:
            codec = av.Codec(name, "w")
        except ValueError:
            continue
        if codec.type == kind:
            result.append(name)
    return tuple(result)


def available(codecs: Mapping[str, str]) -> tuple[str, ...]:
    result = []
    for suffix, codec in codecs.items():
        try:
            av.Codec(codec, "w")
            container = ContainerFormat(
                {".m4a": "ipod", ".aac": "adts", ".mkv": "matroska"}.get(suffix, suffix[1:])
            )
        except (ValueError, FFmpegError):
            continue
        if container.is_output:
            result.append(suffix)
    return tuple(sorted(result))
