import bz2
import gzip
import lzma
from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path
from shutil import copyfileobj
from typing import BinaryIO, Literal

from ..paths import output
from ._common import unpack


@contextmanager
def _stream(path: Path, mode: Literal["rb", "wb"]) -> Generator[BinaryIO, None, None]:
    if path.suffix == ".zst":
        import zstandard

        with zstandard.open(path, mode) as file:
            yield file
    else:
        opener = {".gz": gzip.open, ".bz2": bz2.open, ".xz": lzma.open}.get(path.suffix)
        if not opener:
            raise ValueError("Expected gz, bz2, xz or zst")
        with opener(path, mode) as stream:
            yield stream


def compress(source: str | Path, target: str | Path, *, overwrite: bool = False) -> None:
    with (
        output(target, overwrite) as temp,
        Path(source).open("rb") as src,
        _stream(temp, "wb") as dst,
    ):
        copyfileobj(src, dst)


def decompress(
    source: str | Path, target: str | Path, *, max_bytes: int, overwrite: bool = False
) -> None:
    path = Path(source)
    with output(target, overwrite) as temp, _stream(path, "rb") as src:
        unpack(src, temp, max_bytes)
