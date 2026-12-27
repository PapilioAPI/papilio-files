from collections.abc import Generator


class Buffer:
    def __init__(self, size: int):
        if size <= 0:
            raise ValueError("Block size must be positive")
        self.size = size
        self.pending = bytearray()

    def feed(self, data: bytes) -> Generator[bytes, None, None]:
        if not self.pending and len(data) == self.size:
            yield data
            return
        view = memoryview(data)
        while view:
            if not self.pending and len(view) >= self.size:
                yield bytes(view[: self.size])
                view = view[self.size :]
            else:
                n = self.size - len(self.pending)
                self.pending.extend(view[:n])
                view = view[n:]
                if len(self.pending) == self.size:
                    block = bytes(self.pending)
                    self.pending.clear()
                    yield block
