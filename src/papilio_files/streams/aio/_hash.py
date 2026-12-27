import hashlib
from collections.abc import AsyncGenerator, AsyncIterable


class StreamHash:
    def __init__(self, chunks: AsyncIterable[bytes], *, algorithm: str = "sha256"):
        self._source: AsyncIterable[bytes] | None = chunks
        self._hash = hashlib.new(algorithm)
        if not self._hash.digest_size:
            raise ValueError("Expected fixed-length digest")

    async def __aiter__(self) -> AsyncGenerator[bytes, None]:
        source, self._source = self._source, None
        if source is None:
            raise RuntimeError("Stream already consumed")
        async for data in source:
            self._hash.update(data)
            yield data

    def hexdigest(self) -> str:
        return self._hash.hexdigest()
