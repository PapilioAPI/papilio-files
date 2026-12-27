import hashlib
from collections.abc import Generator, Iterable


class StreamHash:
    def __init__(self, chunks: Iterable[bytes], *, algorithm: str = "sha256"):
        self._source: Iterable[bytes] | None = chunks
        self._hash = hashlib.new(algorithm)
        if not self._hash.digest_size:
            raise ValueError("Expected fixed-length digest")

    def __iter__(self) -> Generator[bytes, None, None]:
        source, self._source = self._source, None
        if source is None:
            raise RuntimeError("Stream already consumed")
        for data in source:
            self._hash.update(data)
            yield data

    def hexdigest(self) -> str:
        return self._hash.hexdigest()
