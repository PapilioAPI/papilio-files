"""Lossless packet transfers between compatible containers."""

from collections.abc import Iterable
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Literal

import av
from av.container import InputContainer, OutputContainer
from av.error import FFmpegError

from .._internal._diagnostics import translate
from .._internal._media import open_input
from .._internal._paths import output
from ..tools.exceptions import ConversionExc


def copy_packets(
    src: InputContainer, dst: OutputContainer, indices: Iterable[int] | None = None
) -> None:
    selected = (
        set(indices)
        if indices is not None
        else {s.index for s in src.streams if s.type in {"audio", "video", "subtitle"}}
    )
    streams = {s.index: dst.add_stream_from_template(s) for s in src.streams if s.index in selected}
    if not streams or selected != streams.keys():
        raise ValueError("Missing selected streams")
    for packet in src.demux():
        if packet.dts is None or packet.stream.index not in streams:
            continue
        packet.stream = streams[packet.stream.index]
        dst.mux(packet)


def remux(
    source: str | Path,
    target: str | Path,
    *,
    tracks: Iterable[int] | None = None,
    overwrite: bool = False,
) -> None:
    with (
        translate(ConversionExc, "remux", FFmpegError, OSError, ValueError),
        open_input(source) as src,
        output(target, overwrite) as temp,
        av.open(str(temp), "w") as dst,
    ):
        copy_packets(src, dst, tracks)


def remove_audio(source: str | Path, target: str | Path, *, overwrite: bool = False) -> None:
    with (
        translate(ConversionExc, "remove_audio", FFmpegError, OSError, ValueError),
        open_input(source) as src,
        output(target, overwrite) as temp,
        av.open(str(temp), "w") as dst,
    ):
        copy_packets(src, dst, [s.index for s in src.streams if s.type in {"video", "subtitle"}])


def extract_audio(
    source: str | Path, target: str | Path, *, index: int = 0, overwrite: bool = False
) -> None:
    with (
        translate(ConversionExc, "extract_audio", FFmpegError, OSError, ValueError, IndexError),
        open_input(source) as src,
        output(target, overwrite) as temp,
        av.open(str(temp), "w") as dst,
    ):
        copy_packets(src, dst, [src.streams.audio[index].index])


def extract_subtitle(
    source: str | Path, target: str | Path, *, index: int = 0, overwrite: bool = False
) -> None:
    with (
        translate(ConversionExc, "extract_subtitle", FFmpegError, OSError, ValueError, IndexError),
        open_input(source) as src,
        output(target, overwrite) as temp,
        av.open(str(temp), "w") as dst,
    ):
        copy_packets(src, dst, [src.streams.subtitles[index].index])


def package(
    source: str | Path, directory: str | Path, *, format: Literal["hls", "dash"], seconds: int = 6
) -> Path:
    """Write segments into a new directory. Splits follow source key frames."""
    if format not in ("hls", "dash") or seconds <= 0:
        raise ValueError("Invalid packaging options")
    dest = Path(directory).absolute()
    if dest.exists():
        raise FileExistsError(dest)
    name = "index.m3u8" if format == "hls" else "index.mpd"
    with (
        translate(ConversionExc, "package", FFmpegError, OSError, ValueError),
        TemporaryDirectory(dir=dest.parent) as tmp,
    ):
        folder = Path(tmp) / "media"
        folder.mkdir()
        options = (
            {"hls_time": str(seconds), "hls_playlist_type": "vod"}
            if format == "hls"
            else {"seg_duration": str(seconds)}
        )
        with (
            open_input(source) as src,
            av.open(str(folder / name), "w", format=format, options=options) as dst,
        ):
            copy_packets(src, dst, [s.index for s in src.streams if s.type in {"audio", "video"}])
        folder.rename(dest)
    return dest / name
