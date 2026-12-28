from collections.abc import AsyncGenerator, AsyncIterable

from papilio_files.detection._mime import HEADER_SIZE
from papilio_files.streams.aio import peek
from papilio_files.streams.aio._file import CheckedStream
from papilio_files.tools.exceptions import FileTooSmallExc
from papilio_files.validation._rules import Rules


class FilePolicy(Rules):
    async def open(self, chunks: AsyncIterable[bytes]) -> CheckedStream:
        source = self._limited(chunks)
        if not self.accept:
            return CheckedStream(source, None)

        prefix, replay = await peek(source, HEADER_SIZE)
        mime = self.check_type(prefix)
        return CheckedStream(replay, mime)

    async def _limited(self, chunks: AsyncIterable[bytes]) -> AsyncGenerator[bytes, None]:
        size = 0
        async for data in chunks:
            size += len(data)
            self.check_size(size)
            yield data
        if size < self.min_bytes:
            raise FileTooSmallExc(self.min_bytes)
