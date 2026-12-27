from collections.abc import Callable
from fractions import Fraction

import numpy as np
from av import AudioResampler, VideoFrame
from av.audio.frame import AudioFrame
from av.audio.stream import AudioStream
from av.container import InputContainer, OutputContainer
from av.video.stream import VideoStream

from ..tools.exceptions import ConversionExc


def audio_clip(
    sample: AudioFrame, start: float, stop: float | None, base: float
) -> AudioFrame | None:
    rate = sample.sample_rate
    timestamp = sample.time or 0
    first = max(0, round((start - timestamp) * rate))
    last = sample.samples if stop is None else min(sample.samples, round((stop - timestamp) * rate))
    if first >= last:
        return None
    data = np.ascontiguousarray(sample.to_ndarray()[:, first:last], dtype=np.float32)
    result = AudioFrame.from_ndarray(data, format="fltp", layout=sample.layout.name)
    result.sample_rate = rate
    result.time_base = Fraction(1, rate)
    result.pts = round((base + timestamp - start) * rate) + first
    return result


def append(
    src: InputContainer,
    dst: OutputContainer,
    video: VideoStream,
    audio: AudioStream | None,
    *,
    start: float,
    stop: float | None,
    base: float,
    rate: Fraction,
    transform: Callable[[VideoFrame], VideoFrame] | None = None,
) -> float:
    """Map one clip onto the output timeline. Preserve relative audio timestamps."""
    if not src.streams.video or bool(src.streams.audio) != (audio is not None):
        raise ConversionExc(operation="tracks")
    origin = (src.start_time or 0) / 1_000_000
    if start:
        src.seek(int((origin + start) * 1_000_000))
    start += origin
    if stop is not None:
        stop += origin
    converter = AudioResampler(format="fltp")
    last = None
    picture_done = False
    audio_done = audio is None
    for packet in src.demux(video=0, audio=0 if audio else ()):
        if picture_done and audio_done:
            break
        if packet.stream.type == "audio" and audio is not None:
            for sound in src.streams.audio[0].decode(packet):
                if stop is not None and (sound.time or 0) >= stop:
                    audio_done = True
                    break
                for part in converter.resample(sound):
                    sample = audio_clip(part, start, stop, base)
                    if sample is not None:
                        dst.mux(audio.encode(sample))
        elif packet.stream.type == "video":
            for frame in src.streams.video[0].decode(packet):
                timestamp = frame.time or 0
                if stop is not None and timestamp >= stop:
                    picture_done = True
                    break
                if timestamp < start:
                    continue
                pts = round((timestamp - start + base) * rate)
                if last is not None and pts <= last:
                    continue
                if transform is not None:
                    frame = transform(frame)
                frame.time_base = 1 / rate
                frame.pts = pts
                dst.mux(video.encode(frame))
                last = pts
    if last is None:
        raise ConversionExc(operation="empty_clip")
    return float((last + 1) / rate)
