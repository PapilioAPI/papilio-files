from collections.abc import Generator, Iterable
from contextlib import contextmanager
from pathlib import Path
from tempfile import SpooledTemporaryFile
from typing import BinaryIO

from ..tools.exceptions import FileTooLargeExc


@contextmanager
def spool(
    chunks: Iterable[bytes],
    *,
    memory: int,
    directory: str | Path | None = None,
    max_bytes: int | None = None,
) -> Generator[SpooledTemporaryFile[bytes], None, None]:
    """Own a seekable replay buffer until context exit."""
    if memory <= 0:
        raise ValueError("Provide a positive memory limit")
    with SpooledTemporaryFile(max_size=memory, dir=str(directory) if directory else None) as file:
        total = 0
        for part in chunks:
            total += len(part)
            if max_bytes is not None and total > max_bytes:
                raise FileTooLargeExc(max_bytes)
            if total > memory and total - len(part) <= memory:
                file.rollover()
            file.write(part)
        file.seek(0)
        yield file


def reader(
    file: BinaryIO | SpooledTemporaryFile[bytes], *, size: int = 262144
) -> Generator[bytes, None, None]:
    if size <= 0:
        raise ValueError("Invalid buffer size")
    while chunk := file.read(size):
        yield chunk


def writer(
    file: BinaryIO | SpooledTemporaryFile[bytes], chunks: Iterable[bytes], *, size: int = 262144
) -> int:
    from ._chunks import blocks

    total = 0
    for part in blocks(chunks, size):
        view = memoryview(part)
        while view:
            written = file.write(view)
            if not written:
                raise OSError("Short write")
            total += written
            view = view[written:]
    return total
