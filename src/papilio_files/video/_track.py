from collections.abc import Generator
from functools import cache

from av.container import InputContainer, OutputContainer
from av.filter import Graph
from av.video.frame import VideoFrame
from av.video.stream import VideoStream

from .._internal._media import available
from ..tools.exceptions import ConversionExc
from ._options import Options, parameters

formats = {".mp4": "libx264", ".webm": "libvpx-vp9", ".mkv": "libx264", ".mov": "libx264"}


def add_track(
    src: InputContainer,
    dst: OutputContainer,
    suffix: str,
    size: tuple[int, int] | None,
    bitrate: int | None,
    fps: int | None = None,
    options: Options | None = None,
    index: int = 0,
) -> VideoStream | None:
    if suffix not in formats:
        return None
    if not src.streams.video:
        raise ConversionExc(operation="video")
    track = src.streams.video[index]
    codec = formats[suffix]
    params = {}
    if options is not None:
        if bitrate is not None:
            raise ValueError("Specify video bitrate once")
        codec = options.codec
        params = parameters(options)
        bitrate = options.bitrate
    width, height = size or (track.width, track.height)
    stream = dst.add_stream(
        codec, rate=fps or track.average_rate or 30, width=width, height=height, options=params
    )
    if not isinstance(stream, VideoStream):
        raise ValueError("Expected video encoder")
    if options is not None:
        stream.pix_fmt = options.pixel_format
    if bitrate is not None:
        stream.bit_rate = bitrate
    return stream


def rate_filter(src: InputContainer, fps: int, index: int = 0) -> Graph:
    graph = Graph()
    source = graph.add_buffer(template=src.streams.video[index])
    rate = graph.add("fps", str(fps))
    sink = graph.add("buffersink")
    source.link_to(rate)
    rate.link_to(sink)
    graph.configure()
    return graph


def filter_frames(graph: Graph, frame: VideoFrame | None) -> Generator[VideoFrame, None, None]:
    graph.push(frame)
    try:
        while True:
            yield graph.vpull()
    except (BlockingIOError, EOFError):
        return


@cache
def supported_formats() -> tuple[str, ...]:
    return available(formats)
