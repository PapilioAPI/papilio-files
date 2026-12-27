from dataclasses import dataclass, field
from typing import ClassVar


@dataclass(frozen=True, slots=True, kw_only=True)
class Encoder:
    """Explicit native encoder, including device-backed encoders."""

    codec: str
    bitrate: int | None = None
    pixel_format: str = "yuv420p"
    parameters: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True, slots=True, kw_only=True)
class H264:
    codec: ClassVar[str] = "libx264"
    crf: int | None = None
    bitrate: int | None = None
    preset: str = "medium"
    pixel_format: str = "yuv420p"
    cbr: bool = False


class H265(H264):
    codec = "libx265"


@dataclass(frozen=True, slots=True, kw_only=True)
class VP9:
    codec: ClassVar[str] = "libvpx-vp9"
    crf: int | None = None
    bitrate: int | None = None
    speed: int = 2
    pixel_format: str = "yuv420p"


class AV1(VP9):
    codec = "libsvtav1"


Options = Encoder | H264 | VP9


def parameters(options: Options) -> dict[str, str]:
    if options.bitrate is not None and options.bitrate <= 0:
        raise ValueError("Invalid bitrate")
    if isinstance(options, Encoder):
        return options.parameters.copy()
    result = {}
    if options.crf is not None:
        if options.bitrate is not None or not 0 <= options.crf <= (
            51 if isinstance(options, H264) else 63
        ):
            raise ValueError("Choose a valid CRF or bitrate")
        result["crf"] = str(options.crf)
        if options.codec == "libvpx-vp9":
            result["b"] = "0"
    if isinstance(options, H264):
        result["preset"] = options.preset
        if options.cbr:
            if not options.bitrate:
                raise ValueError("CBR requires bitrate")
            result.update(
                minrate=str(options.bitrate),
                maxrate=str(options.bitrate),
                bufsize=str(2 * options.bitrate),
            )
            if options.codec == "libx264":
                result["nal-hrd"] = "cbr"
            else:
                result["x265-params"] = "strict-cbr=1"
    else:
        result["preset" if isinstance(options, AV1) else "cpu-used"] = str(options.speed)
    return result


def codecs() -> tuple[str, ...]:
    from .._internal._media import encoders

    return encoders("video")
