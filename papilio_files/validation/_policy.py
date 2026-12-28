from collections.abc import Generator, Iterable

from papilio_files.detection._mime import HEADER_SIZE
from papilio_files.streams import peek
from papilio_files.streams._file import CheckedStream
from papilio_files.tools.exceptions import FileTooSmallExc
from papilio_files.validation._rules import Rules


class FilePolicy(Rules):
    def open(self, chunks: Iterable[bytes]) -> CheckedStream:
        source = self._limited(chunks)
        if not self.accept:
            return CheckedStream(source, None)

        prefix, replay = peek(source, HEADER_SIZE)
        mime = self.check_type(prefix)
        return CheckedStream(replay, mime)

    def _limited(self, chunks: Iterable[bytes]) -> Generator[bytes, None, None]:
        size = 0
        for data in chunks:
            size += len(data)
            self.check_size(size)
            yield data
        if size < self.min_bytes:
            raise FileTooSmallExc(self.min_bytes)
