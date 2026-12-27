from ._analysis import peak, silence, waveform
from ._channels import join_channels, mix, split_channels
from ._edit import merge, normalize, split, trim, volume
from ._effects import (
    fade,
    loudness,
    normalize_loudness,
    pitch,
    remove_silence,
    speed,
)
from ._frames import frames
from ._options import AAC, FLAC, MP3, WAV, Opus, codecs
from ._tags import cover, tag_mp3
from ._track import supported_formats as formats

__all__ = [
    "tag_mp3",
    "cover",
    "waveform",
    "fade",
    "remove_silence",
    "speed",
    "pitch",
    "mix",
    "split_channels",
    "join_channels",
    "loudness",
    "normalize_loudness",
    "MP3",
    "AAC",
    "FLAC",
    "Opus",
    "WAV",
    "codecs",
    "formats",
    "split",
    "frames",
    "peak",
    "silence",
    "normalize",
    "volume",
    "trim",
    "merge",
]
