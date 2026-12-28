from collections.abc import Callable, Generator, Iterable
from pathlib import Path
from time import monotonic

from papilio_files.streams._buffer import Buffer


def read(path: str | Path, *, size: int = 262144) -> Generator[bytes, None, None]:
    if size <= 0:
        raise ValueError("Chunk size must be positive")
    with Path(path).open("rb") as file:
        while part := file.read(size):
            yield part


def blocks(source: Iterable[bytes], size: int) -> Generator[bytes, None, None]:
    buffer = Buffer(size)
    for part in source:
        for block in buffer.feed(part):
            yield block
    if buffer.pending:
        yield bytes(buffer.pending)


def progress(
    source: Iterable[bytes], notify: Callable[[int], None]
) -> Generator[bytes, None, None]:
    total = 0
    for part in source:
        yield part
        total += len(part)
        notify(total)


def throttle(source: Iterable[bytes], bytes_per_second: int) -> Generator[bytes, None, None]:
    from time import sleep

    if bytes_per_second <= 0:
        raise ValueError("Rate must be positive")
    start = monotonic()
    size = 0
    for part in source:
        size += len(part)
        wait = start + size / bytes_per_second - monotonic()
        if wait > 0:
            sleep(wait)
        yield part


def peek(source: Iterable[bytes], size: int) -> tuple[bytes, Generator[bytes, None, None]]:
    """Read at most size header bytes and replay all data without seeking."""
    if size < 0:
        raise ValueError("Negative header size")
    stream = iter(source)
    header = bytearray()
    tail = memoryview(b"")
    if size:
        for part in stream:
            needed = size - len(header)
            header.extend(part[:needed])
            if len(header) == size:
                tail = memoryview(part)[needed:]
                break
    prefix = bytes(header)

    def replay() -> Generator[bytes, None, None]:
        if prefix:
            yield prefix
        if tail:
            yield bytes(tail)
        for part in stream:
            yield part

    return prefix, replay()


def take(source: Iterable[bytes], length: int, *, offset: int = 0) -> Generator[bytes, None, None]:
    if length < 0 or offset < 0:
        raise ValueError("Negative byte range")
    if not length:
        return
    for part in source:
        if offset >= len(part):
            offset -= len(part)
            continue
        chunk = part[offset : offset + length]
        offset = 0
        yield chunk
        length -= len(chunk)
        if not length:
            return


def broadcast(source: Iterable[bytes], *writers: Callable[[bytes], object]) -> int:
    """Forward each chunk to every sink before consuming another one."""
    if not writers:
        raise ValueError("Expected at least one destination")
    total = 0
    for part in source:
        for write in writers:
            write(part)
        total += len(part)
    return total
