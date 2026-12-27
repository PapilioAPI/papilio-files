from collections.abc import Generator
from itertools import zip_longest
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from ..tools.exceptions import ConversionExc
from ._edit import write_blocks
from ._options import Options
from ._samples import samples

Block = tuple[int, NDArray[np.float32]]


def aligned(source: str | Path, offset: float = 0) -> Generator[Block, None, None]:
    """Align independently decoded inputs by sample count, regardless of codec frame size."""
    size = 8192
    buf = None
    used = 0
    rate = 0
    for rate, data in samples(source):
        if buf is None:
            buf = np.zeros((data.shape[0], size), dtype=np.float32)
            delay, used = divmod(round(rate * offset), size)
            for _ in range(delay):
                yield rate, np.zeros_like(buf)
        while data.shape[1]:
            n = min(size - used, data.shape[1])
            buf[:, used : used + n] = data[:, :n]
            used += n
            data = data[:, n:]
            if used == size:
                yield rate, buf
                buf = np.empty_like(buf)
                used = 0
    if buf is None:
        raise ConversionExc(operation="empty_audio")
    if used:
        yield rate, buf[:, :used]


def mix(
    source: str | Path,
    overlay: str | Path,
    target: str | Path,
    *,
    offset: float = 0,
    gain: float = 1,
    options: Options | None = None,
    overwrite: bool = False,
) -> None:
    if offset < 0:
        raise ValueError("Expected non-negative offset")
    write_blocks(mixed(source, overlay, offset, gain), target, overwrite, options=options)


def mixed(
    source: str | Path, overlay: str | Path, offset: float, gain: float
) -> Generator[Block, None, None]:
    for base, layer in zip_longest(aligned(source), aligned(overlay, offset)):
        if layer is None:
            yield base
            continue
        rate, b = layer
        if base is None:
            yield rate, b * gain
            continue
        other, a = base
        if rate != other or a.shape[0] != b.shape[0]:
            raise ValueError("Expected matching rate and channels")
        out = np.zeros((a.shape[0], max(a.shape[1], b.shape[1])), dtype=np.float32)
        out[:, : a.shape[1]] = a
        out[:, : b.shape[1]] += b * gain
        yield rate, out


def split_channels(
    source: str | Path,
    left: str | Path,
    right: str | Path,
    *,
    options: Options | None = None,
    overwrite: bool = False,
) -> None:
    if Path(left).resolve() == Path(right).resolve():
        raise ValueError("Expected separate outputs")
    # Read the input again for the second output before replacing an in-place source.
    targets = [(0, left), (1, right)]
    if Path(left).resolve() == Path(source).resolve():
        targets.reverse()
    for index, path in targets:
        write_blocks(channel(source, index), path, overwrite, options=options)


def channel(source: str | Path, index: int) -> Generator[Block, None, None]:
    for rate, data in samples(source):
        if data.shape[0] != 2:
            raise ValueError("Expected stereo source")
        yield rate, data[index : index + 1]


def join_channels(
    left: str | Path,
    right: str | Path,
    target: str | Path,
    *,
    options: Options | None = None,
    overwrite: bool = False,
) -> None:
    write_blocks(joined(left, right), target, overwrite, options=options)


def joined(left: str | Path, right: str | Path) -> Generator[Block, None, None]:
    for (rate, a), (other, b) in zip(aligned(left), aligned(right), strict=True):
        if rate != other or a.shape != b.shape or a.shape[0] != 1:
            raise ValueError("Expected matching mono channels")
        yield rate, np.vstack((a, b))
