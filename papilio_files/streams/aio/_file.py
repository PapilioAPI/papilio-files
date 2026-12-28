from collections.abc import AsyncGenerator, AsyncIterable

from papilio_files.detection._mime import HEADER_SIZE, detect_mime

from ._hash import StreamHash


class CheckedStream:
    def __init__(self, chunks: AsyncGenerator[bytes, None], mime_type: str | None):
        self.chunks = chunks
        self.mime_type = mime_type

    def __aiter__(self) -> AsyncGenerator[bytes, None]:
        return self.chunks


class FileStream:
    def __init__(self, chunks: AsyncIterable[bytes], *, algorithm: str = "sha256"):
        self._source = StreamHash(chunks, algorithm=algorithm)
        self._mime = chunks.mime_type if isinstance(chunks, CheckedStream) else None
        self.mime_type: str | None = None
        self.size = 0

    async def __aiter__(self) -> AsyncGenerator[bytes, None]:
        header = bytearray()
        async for part in self._source:
            if self._mime is None and len(header) < HEADER_SIZE:
                header.extend(part[: HEADER_SIZE - len(header)])
            self.size += len(part)
            yield part
        if self._mime:
            self.mime_type = self._mime
        else:
            prefix = bytes(header)
            self.mime_type = detect_mime(prefix)

    def hexdigest(self) -> str:
        if self.mime_type is None:
            raise RuntimeError("Stream has not reached EOF")
        return self._source.hexdigest()
