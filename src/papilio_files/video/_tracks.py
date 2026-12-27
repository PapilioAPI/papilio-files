"""Interleave compatible compressed tracks without decoding pictures."""

from collections.abc import Generator
from heapq import merge
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Literal

import av
from av.container import InputContainer, OutputContainer
from av.error import FFmpegError
from av.packet import Packet

from .._internal._diagnostics import translate
from .._internal._media import open_input
from .._internal._paths import output
from ..tools.exceptions import ConversionExc


def packets(
    source: InputContainer, dst: OutputContainer, indices: set[int], factor: float = 1
) -> Generator[Packet, None, None]:
    tracks = {
        s.index: dst.add_stream_from_template(s) for s in source.streams if s.index in indices
    }
    for packet in source.demux():
        if packet.dts is None or packet.stream.index not in tracks:
            continue
        if factor != 1:
            packet.dts = round(packet.dts / factor)
            if packet.pts is not None:
                packet.pts = round(packet.pts / factor)
            if packet.duration:
                packet.duration = round(packet.duration / factor)
        packet.stream = tracks[packet.stream.index]
        yield packet


def combine(
    source: str | Path,
    extra: str | Path,
    target: str | Path,
    *,
    kind: Literal["audio", "subtitle"],
    index: int = 0,
    replace: bool = False,
    overwrite: bool = False,
    factor: float = 1,
) -> None:
    with (
        translate(ConversionExc, "combine", FFmpegError, OSError, ValueError, IndexError),
        open_input(source) as src,
        open_input(extra) as other,
        output(target, overwrite) as temp,
        av.open(str(temp), "w") as dst,
    ):
        main = {
            s.index
            for s in src.streams
            if s.type in {"video", "audio", "subtitle"} and not (replace and s.type == kind)
        }
        track = (other.streams.audio if kind == "audio" else other.streams.subtitles)[index]
        original = packets(src, dst, main, factor)
        added = packets(other, dst, {track.index})
        for packet in merge(original, added, key=lambda p: (p.dts or 0) * (p.time_base or 0)):
            dst.mux(packet)


def add_audio(
    source: str | Path,
    audio: str | Path,
    target: str | Path,
    *,
    index: int = 0,
    replace: bool = False,
    overwrite: bool = False,
) -> None:
    combine(source, audio, target, kind="audio", index=index, replace=replace, overwrite=overwrite)


def add_subtitle(
    source: str | Path,
    subtitle: str | Path,
    target: str | Path,
    *,
    index: int = 0,
    overwrite: bool = False,
) -> None:
    combine(source, subtitle, target, kind="subtitle", index=index, overwrite=overwrite)


def speed(
    source: str | Path, target: str | Path, factor: float, *, overwrite: bool = False
) -> None:
    """Scale picture timestamps. Stretch the first audio track without changing pitch."""
    from ..audio import speed as stretch

    if factor <= 0:
        raise ValueError("Expected positive speed")
    with open_input(source) as src:
        if not src.streams.video:
            raise ConversionExc(operation="speed")
        if not src.streams.audio:
            with output(target, overwrite) as temp, av.open(str(temp), "w") as dst:
                for packet in packets(src, dst, {s.index for s in src.streams.video}, factor):
                    dst.mux(packet)
            return
    with TemporaryDirectory() as tmp:
        audio = Path(tmp) / ("sound.ogg" if Path(target).suffix == ".webm" else "sound.m4a")
        stretch(source, audio, factor)
        combine(
            source, audio, target, kind="audio", replace=True, overwrite=overwrite, factor=factor
        )
