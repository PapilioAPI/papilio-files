from collections.abc import AsyncGenerator, AsyncIterable, Awaitable, Callable
from pathlib import Path
from time import monotonic

from papilio_files.streams._buffer import Buffer


async def read(path: str | Path, *, size: int = 262144) -> AsyncGenerator[bytes, None]:
    import anyio

    if size <= 0:
        raise ValueError("Chunk size must be positive")
    async with await anyio.open_file(path, "rb") as file:
        while part := await file.read(size):
            yield part


async def blocks(source: AsyncIterable[bytes], size: int) -> AsyncGenerator[bytes, None]:
    buffer = Buffer(size)
    async for part in source:
        for block in buffer.feed(part):
            yield block
    if buffer.pending:
        yield bytes(buffer.pending)


async def progress(
    source: AsyncIterable[bytes], notify: Callable[[int], Awaitable[None]]
) -> AsyncGenerator[bytes, None]:
    total = 0
    async for part in source:
        yield part
        total += len(part)
        await notify(total)


async def throttle(
    source: AsyncIterable[bytes], bytes_per_second: int
) -> AsyncGenerator[bytes, None]:
    from asyncio import sleep

    if bytes_per_second <= 0:
        raise ValueError("Rate must be positive")
    start = monotonic()
    size = 0
    async for part in source:
        size += len(part)
        wait = start + size / bytes_per_second - monotonic()
        if wait > 0:
            await sleep(wait)
        yield part


async def peek(
    source: AsyncIterable[bytes], size: int
) -> tuple[bytes, AsyncGenerator[bytes, None]]:
    """Read at most size header bytes and replay all data without seeking."""
    if size < 0:
        raise ValueError("Negative header size")
    stream = aiter(source)
    header = bytearray()
    tail = memoryview(b"")
    if size:
        async for part in stream:
            needed = size - len(header)
            header.extend(part[:needed])
            if len(header) == size:
                tail = memoryview(part)[needed:]
                break
    prefix = bytes(header)

    async def replay() -> AsyncGenerator[bytes, None]:
        if prefix:
            yield prefix
        if tail:
            yield bytes(tail)
        async for part in stream:
            yield part

    return prefix, replay()


async def take(
    source: AsyncIterable[bytes], length: int, *, offset: int = 0
) -> AsyncGenerator[bytes, None]:
    if length < 0 or offset < 0:
        raise ValueError("Negative byte range")
    if not length:
        return
    async for part in source:
        if offset >= len(part):
            offset -= len(part)
            continue
        chunk = part[offset : offset + length]
        offset = 0
        yield chunk
        length -= len(chunk)
        if not length:
            return


async def broadcast(
    source: AsyncIterable[bytes], *writers: Callable[[bytes], Awaitable[object]]
) -> int:
    """Forward each chunk to every sink before consuming another one."""
    if not writers:
        raise ValueError("Expected at least one destination")
    total = 0
    async for part in source:
        for write in writers:
            await write(part)
        total += len(part)
    return total
