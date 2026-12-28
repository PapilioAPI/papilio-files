from __future__ import annotations

from collections.abc import AsyncGenerator, AsyncIterable
from contextlib import asynccontextmanager
from pathlib import Path
from typing import TYPE_CHECKING

from ...tools.exceptions import FileTooLargeExc

if TYPE_CHECKING:
    from anyio import AsyncFile, SpooledTemporaryFile


@asynccontextmanager
async def spool(
    chunks: AsyncIterable[bytes],
    *,
    memory: int,
    directory: str | Path | None = None,
    max_bytes: int | None = None,
) -> AsyncGenerator[SpooledTemporaryFile[bytes], None]:
    from anyio import SpooledTemporaryFile

    if memory <= 0:
        raise ValueError("Provide a positive memory limit")
    async with SpooledTemporaryFile(
        max_size=memory, dir=str(directory) if directory else None
    ) as file:
        total = 0
        async for part in chunks:
            total += len(part)
            if max_bytes is not None and total > max_bytes:
                raise FileTooLargeExc(max_bytes)
            if total > memory and total - len(part) <= memory:
                await file.rollover()
            await file.write(part)
        await file.seek(0)
        yield file


async def reader(file: AsyncFile[bytes], *, size: int = 262144) -> AsyncGenerator[bytes, None]:
    if size <= 0:
        raise ValueError("Invalid buffer size")
    while chunk := await file.read(size):
        yield chunk


async def writer(
    file: AsyncFile[bytes], chunks: AsyncIterable[bytes], *, size: int = 262144
) -> int:
    from ._chunks import blocks

    total = 0
    async for part in blocks(chunks, size):
        view = memoryview(part)
        while view:
            written = await file.write(view)
            if not written:
                raise OSError("Short write")
            total += written
            view = view[written:]
    return total
