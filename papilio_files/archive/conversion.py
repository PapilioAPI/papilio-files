"""Repack regular members without extracting paths to the filesystem."""

import tarfile
from pathlib import Path, PurePosixPath
from shutil import copyfileobj
from tarfile import TarError, TarInfo
from zipfile import ZIP_DEFLATED, BadZipFile, ZipFile

from ..diagnostics import translate
from ..paths import output
from ..tools.exceptions import ArchiveExc, FilePropertyExc, FileTooLargeExc
from .tar import _mode


class _Budget:
    def __init__(self, max_bytes: int, max_files: int):
        self.max_files = max_files
        self.max_bytes = max_bytes
        self.used = 0
        self.names: set[str] = set()

    def add(self, name: str, size: int) -> None:
        path = PurePosixPath(name)
        if path.is_absolute() or ".." in path.parts or "\\" in name or ":" in name or not path.name:
            raise ArchiveExc(operation="unsafe_member")
        key = str(path)
        if key in self.names:
            raise ArchiveExc(operation="duplicate_member")
        self.used += size
        if self.used > self.max_bytes:
            raise FileTooLargeExc(self.max_bytes)
        self.names.add(key)
        count = len(self.names)
        if count > self.max_files:
            raise FilePropertyExc("members", count, self.max_files)


def to_zip(
    source: str | Path,
    target: str | Path,
    *,
    max_bytes: int,
    max_files: int,
    overwrite: bool = False,
) -> None:
    budget = _Budget(max_bytes, max_files)
    with (
        translate(ArchiveExc, "to_zip", OSError, TarError, BadZipFile, EOFError),
        output(target, overwrite) as temp,
        tarfile.open(source, "r|*") as src,
        ZipFile(temp, "w", compression=ZIP_DEFLATED) as dst,
    ):
        for member in src:
            if member.isdir():
                continue
            if not member.isfile():
                raise ArchiveExc(operation="special_member")
            budget.add(member.name, member.size)
            stream = src.extractfile(member)
            if stream is None:
                raise ArchiveExc(operation="to_zip")
            with stream, dst.open(member.name, "w", force_zip64=True) as file:
                copyfileobj(stream, file)


def to_tar(
    source: str | Path,
    target: str | Path,
    *,
    max_bytes: int,
    max_files: int,
    overwrite: bool = False,
) -> None:
    budget = _Budget(max_bytes, max_files)
    with (
        translate(ArchiveExc, "to_tar", OSError, TarError, BadZipFile, RuntimeError, EOFError),
        output(target, overwrite) as temp,
        ZipFile(source) as src,
    ):
        mode = _mode(target)
        with tarfile.open(temp, mode) as dst:
            for item in src.infolist():
                if item.is_dir():
                    continue
                budget.add(item.filename, item.file_size)
                member = TarInfo(item.filename)
                member.size = item.file_size
                with src.open(item) as file:
                    dst.addfile(member, file)
