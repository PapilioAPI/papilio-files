import tarfile
from collections.abc import Iterable
from pathlib import Path
from typing import Literal

from .._internal._diagnostics import translate
from .._internal._paths import output
from ..tools.exceptions import ArchiveExc
from ._common import sources, unpack

Mode = Literal["w", "w:gz", "w:bz2", "w:xz"]
modes: dict[str, Mode] = {
    ".tar": "w",
    ".tar.gz": "w:gz",
    ".tgz": "w:gz",
    ".tar.xz": "w:xz",
    ".tar.bz2": "w:bz2",
}


def _mode(path: str | Path) -> Mode:
    for suffix, mode in modes.items():
        if str(path).endswith(suffix):
            return mode
    raise ValueError("Expected a TAR extension")


def pack(paths: Iterable[str | Path], target: str | Path, *, overwrite: bool = False) -> None:
    with (
        output(target, overwrite) as temp,
        translate(ArchiveExc, "pack", tarfile.TarError, OSError),
    ):
        with tarfile.open(temp, _mode(target), dereference=True) as archive:
            for file in sources(paths):
                archive.add(file, arcname=file.name, recursive=False)


def members(path: str | Path) -> list[str]:
    with (
        translate(ArchiveExc, "members", tarfile.TarError, OSError),
        tarfile.open(path, "r|*") as archive,
    ):
        return [item.name for item in archive]


def extract(
    path: str | Path, member: str, target: str | Path, *, max_bytes: int, overwrite: bool = False
) -> None:
    with (
        output(target, overwrite) as temp,
        translate(ArchiveExc, "extract", tarfile.TarError, OSError),
    ):
        with tarfile.open(path, "r|*") as archive:
            for item in archive:
                if item.name != member:
                    continue
                if not item.isfile():
                    raise ArchiveExc(operation="extract")
                src = archive.extractfile(item)
                if src is None:
                    raise ArchiveExc(operation="extract")
                with src:
                    unpack(src, temp, max_bytes)
                return
            raise ArchiveExc(operation="extract")
