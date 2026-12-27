from collections.abc import Iterable
from pathlib import Path
from zipfile import ZIP_DEFLATED, BadZipFile, ZipFile

from .._internal._diagnostics import translate
from .._internal._paths import output
from ..tools.exceptions import ArchiveExc
from ._common import sources, unpack


def pack(
    paths: Iterable[str | Path],
    target: str | Path,
    *,
    overwrite: bool = False,
    compression: int = ZIP_DEFLATED,
) -> None:
    with output(target, overwrite) as temp, translate(ArchiveExc, "pack", BadZipFile, OSError):
        with ZipFile(temp, "w", compression=compression) as archive:
            for file in sources(paths):
                archive.write(file, file.name)


def members(path: str | Path) -> list[str]:
    with translate(ArchiveExc, "members", BadZipFile, OSError), ZipFile(path) as archive:
        return archive.namelist()


def extract(
    path: str | Path,
    member: str,
    target: str | Path,
    *,
    max_bytes: int,
    password: bytes | None = None,
    overwrite: bool = False,
) -> None:
    with (
        output(target, overwrite) as temp,
        translate(ArchiveExc, "extract", BadZipFile, KeyError, OSError, RuntimeError, EOFError),
    ):
        with ZipFile(path) as archive, archive.open(member, pwd=password) as src:
            unpack(src, temp, max_bytes)


def verify(
    path: str | Path, *, max_bytes: int, max_files: int, password: bytes | None = None
) -> None:
    """Check CRC without expanding archive members onto disk."""
    from ..tools.exceptions import FilePropertyExc, FileTooLargeExc

    total = 0
    with (
        translate(ArchiveExc, "verify", BadZipFile, OSError, RuntimeError, EOFError),
        ZipFile(path) as archive,
    ):
        items = archive.infolist()
        if len(items) > max_files:
            raise FilePropertyExc("members", len(items), max_files)
        for item in items:
            if total + item.file_size > max_bytes:
                raise FileTooLargeExc(max_bytes)
            with archive.open(item, pwd=password) as file:
                while data := file.read(262144):
                    total += len(data)
                    if total > max_bytes:
                        raise FileTooLargeExc(max_bytes)
