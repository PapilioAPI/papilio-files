from collections.abc import Iterable
from lzma import LZMAError
from pathlib import Path

from py7zr import SevenZipFile
from py7zr.exceptions import ArchiveError, PasswordRequired
from py7zr.io import Py7zIO, WriterFactory

from .._internal._diagnostics import translate
from .._internal._paths import output
from ..tools.exceptions import ArchiveExc, FileTooLargeExc
from ._common import sources


def pack(
    paths: Iterable[str | Path],
    target: str | Path,
    *,
    password: str | None = None,
    overwrite: bool = False,
) -> None:
    with (
        translate(ArchiveExc, "pack", ArchiveError, OSError),
        output(target, overwrite) as temp,
        SevenZipFile(
            temp, "w", password=password, header_encryption=password is not None
        ) as archive,
    ):
        for path in sources(paths):
            archive.write(path, path.name)


def members(path: str | Path, *, password: str | None = None) -> list[str]:
    with (
        translate(
            ArchiveExc,
            "members",
            ArchiveError,
            PasswordRequired,
            LZMAError,
            OSError,
            ValueError,
            EOFError,
        ),
        SevenZipFile(path, password=password) as archive,
    ):
        return archive.getnames()


class _Sink(Py7zIO):
    def __init__(self, path: Path, limit: int):
        self.file = path.open("w+b")
        self.limit = limit

    def write(self, s: bytes | bytearray) -> int:
        if self.file.tell() + len(s) > self.limit:
            raise FileTooLargeExc(self.limit)
        return self.file.write(s)

    def read(self, size: int | None = None) -> bytes:
        return self.file.read(-1 if size is None else size)

    def seek(self, offset: int, whence: int = 0) -> int:
        return self.file.seek(offset, whence)

    def flush(self) -> None:
        self.file.flush()

    def size(self) -> int:
        return self.file.tell()


class _Factory(WriterFactory):
    def __init__(self, sink: _Sink):
        self.sink = sink
        self.created = False

    def create(self, filename: str) -> Py7zIO:
        if self.created:
            raise ArchiveExc(operation="duplicate")
        self.created = True
        return self.sink


def extract(
    path: str | Path,
    member: str,
    target: str | Path,
    *,
    max_bytes: int,
    password: str | None = None,
    overwrite: bool = False,
) -> None:
    with (
        translate(
            ArchiveExc,
            "extract",
            ArchiveError,
            PasswordRequired,
            LZMAError,
            OSError,
            ValueError,
            EOFError,
        ),
        output(target, overwrite) as temp,
        SevenZipFile(path, password=password) as archive,
    ):
        sink = _Sink(temp, max_bytes)
        with sink.file:
            factory = _Factory(sink)
            archive.extract(targets=[member], factory=factory)
            if not factory.created:
                raise ArchiveExc(operation="extract")
